"""One entry point for pretraining and the three inference tasks."""
import argparse
import json
import random
import numpy as np
import pandas as pd
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from train import ROOT, PROFILES, pretrain, load_net
from prior import Scale
from model import sample
from loans import load_data, subset, save_table
from metrics import generation, imputation, fill_values
from scenarios import benchmark

TASKS = ("generate", "conditional", "impute")


def vote(stack, context, levels):
    out = stack.mean(0)
    for j in np.flatnonzero(levels):
        k = levels[j]
        seen = context[np.isfinite(context[:, j]), j].astype(int)
        mode = np.bincount(seen, minlength=k).argmax()
        counts = np.zeros((len(out), k), dtype=int)
        for draw in stack:
            counts[np.arange(len(out)), draw[:, j].astype(int)] += 1
        counts *= 2
        counts[:, mode] += 1
        out[:, j] = counts.argmax(1)
    return out


@torch.inference_mode()
def infer(net, context, query, levels, steps, copies, batch_size, impute):
    device = next(net.parameters()).device
    scale = Scale(context, levels)
    def tensor(x):
        return torch.as_tensor(scale.apply(x), device=device)
    sizes = torch.as_tensor(levels, device=device)
    result = []
    with torch.autocast("cuda", enabled=device.type == "cuda", dtype=torch.bfloat16):
        memory = net.encode(tensor(context), sizes)
        for start in range(0, len(query), batch_size):
            block = query[start:start+batch_size]
            print(f"  Query {start+1}-{start+len(block)}/{len(query)} | N={steps}, M={copies}", flush=True)
            z = tensor(block).repeat(copies, 1)
            draws = sample(net, memory, z, sizes, steps, impute)
            decoded = scale.apply(draws.float().cpu().numpy(), inverse=True)
            filled = vote(decoded.reshape(copies, len(block), -1), context, levels)
            result.append(np.where(np.isnan(block), filled, block))
    return np.vstack(result)


def plots(folder, root, frame):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for i, ax in enumerate(axes, 1):
        log = pd.read_csv(root / f"loss_stage{i}.csv")
        ax.plot(log.step, log.loss, color="#176766")
        ax.set(title=f"Stage {i}", xlabel="Update", ylabel="EDM + GIDD loss")
    fig.tight_layout()
    fig.savefig(folder / "training.png", dpi=160)
    plt.close(fig)
    columns = [k for k in ("num_w1", "cat_tv", "corr_mae", "rmse", "misclassification")
               if k in frame and frame[k].notna().any()]
    if columns:
        ax = frame.groupby("task")[columns].mean().plot.bar(figsize=(10, 5), rot=0)
        ax.set(title="B_cutoff_v1 | Mean error by task", ylabel="Error")
        ax.figure.tight_layout()
        ax.figure.savefig(folder / "errors.png", dpi=160)
        plt.close(ax.figure)


def evaluate(net, args):
    quick = args.profile == "quick"
    limit = args.limit if args.limit is not None else {"quick": 256, "local": 2048, "paper": 0}[args.profile]
    train, test, levels, names, states = load_data(args.label, limit)
    root = ROOT / "outputs" / args.profile
    folder = root / f"{args.task}_{args.label}_n{limit}_{args.scoring}"
    folder.mkdir(parents=True, exist_ok=True)
    config = dict(vars(args), actual_train=len(train), actual_test=len(test),
                  context=min(8192, len(train)), profile_config=PROFILES[args.profile])
    (folder / "config.json").write_text(json.dumps(config, indent=2), encoding="utf-8")
    if args.task == "scenarios":
        torch.manual_seed(42)
        benchmark(infer, net, train, test, levels, folder, args)
        print(f"Results: {folder}")
        return
    scores = []
    tasks = TASKS if args.task == "all" else [args.task]
    for task in tasks:
        for seed in range(1 if quick else 3):
            print(f"\n{task} | seed={seed}", flush=True)
            rng = np.random.default_rng(seed)
            random.seed(seed)
            np.random.seed(seed)
            torch.manual_seed(seed)
            missing = task == "impute"
            if missing:
                injected = (rng.random(train.shape) < .3) & np.isfinite(train)
                injected[:, -1] = False
                query = train.copy()
                query[injected] = np.nan
                context = subset(query, 8192, seed, stratified=True)
                if np.isnan(context).all(0).any():
                    raise ValueError("All context values missing in a column. Increase --limit.")
                steps, copies = (4, 2) if quick else (16, 8)
            else:
                query = np.full_like(train, np.nan)
                if task == "conditional":
                    query[:, -1] = train[:, -1]
                context = subset(train, 8192, seed, stratified=False)
                steps, copies = (8 if quick else 128), 1
            data = infer(net, context, query, levels, steps, copies, args.batch, missing)
            save_table(folder / f"{task}_seed{seed}.csv", data, names, states)
            if missing:
                np.save(folder / f"injected_seed{seed}.npy", injected)
                baseline = np.where(np.isnan(query), fill_values(query, levels), query)
                scores.append(dict(task="mean_mode", seed=seed,
                                   **imputation(train, baseline, injected, levels)))
                metrics = imputation(train, data, injected, levels)
            else:
                metrics = generation(train, data, test, levels, args.scoring, task=="conditional")
            print(metrics, flush=True)
            scores.append(dict(task=task, seed=seed, **metrics))
            frame = pd.DataFrame(scores)
            frame.to_csv(folder / "metrics.csv", index=False, na_rep="NA")
            frame.drop(columns="seed").groupby("task").mean().to_csv(folder / "summary.csv", na_rep="NA")
    plots(folder, root, frame)
    print(f"Results: {folder}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile", choices=PROFILES, default="quick")
    ap.add_argument("--device", choices=["cpu", "cuda"], default="cuda")
    ap.add_argument("--task", choices=["all", "train", "scenarios", *TASKS], default="all")
    ap.add_argument("--label", choices=["default_event", "payoff_event"], default="default_event")
    ap.add_argument("--limit", type=int, help="Rows per split, 0 means all")
    ap.add_argument("--batch", type=int, default=64, help="Query rows per block")
    ap.add_argument("--scoring", choices=["local", "paper"], default="local")
    args = ap.parse_args()
    if args.limit is not None and args.limit != 0 and args.limit < 32:
        ap.error("--limit must be 0 or at least 32")
    if args.batch < 1:
        ap.error("--batch must be positive")
    if args.device == "cuda" and not torch.cuda.is_available():
        ap.error("CUDA unavailable. Check PyTorch or use --device cpu.")
    device = torch.device(args.device)
    print("Device", torch.cuda.get_device_name() if device.type == "cuda" else "CPU", flush=True)
    torch.set_num_threads(4)
    if args.task in ("train", "all"):
        net = pretrain(args.profile, device)
    else:
        net = load_net(args.profile, device)
    if args.task != "train":
        evaluate(net, args)


if __name__ == "__main__":
    main()
