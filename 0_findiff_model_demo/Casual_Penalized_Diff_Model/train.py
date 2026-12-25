"""Điểm bắt đầu. Xem README.md trước khi chạy cấu hình đầy đủ."""
import argparse
import csv
import hashlib
import json
import random
from time import perf_counter

import numpy as np
import torch

from diffusion import TabDDPM
from experiment import ROOT, Codec, SCENARIOS, MAIN, Posterior, read_loans, reference
from report import METHODS, aggregate, evaluate, figure

PAPER = dict(steps=20000, batch=2000, diffusion=1000, lr=3e-4, warmup=10000,
             interval=100, tables=10, rows=2000, weight=1., rho=.2, cap=1.,
             draws=8000, repeats=20, eval_rows=3000, checkpoint=500)
QUICK = dict(PAPER, steps=100, batch=256, diffusion=32, warmup=50,
             interval=25, tables=2, rows=2000, draws=128, repeats=2,
             eval_rows=2000, checkpoint=50)


def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def grad_norm(grads):
    return torch.stack([p.norm() for p in grads]).norm()


def penalize(model, codec, posterior, ref_post, cfg, baseline, step):
    # Algorithm 1. Giữ g_gen riêng. Cộng dồn g_causal trên m bảng độc lập.
    params = list(model.parameters())
    gen = [p.grad for p in params]
    model.zero_grad(set_to_none=True)
    distances = []
    for j in range(cfg["tables"]):
        print(f"  bước {step} | phạt ATE {j+1}/{cfg['tables']}", flush=True)
        rows, path = model.sample(cfg["rows"], keep=True)
        post = posterior(codec.decode(rows))
        distance = float(np.abs(ref_post - post).mean())
        distances.append(distance)
        multiplier = cfg["weight"] * (distance-baseline) / cfg["tables"]
        model.score_backward(path, multiplier)
        del path
    causal = [p.grad for p in params]
    alpha = (cfg["cap"] * grad_norm(gen) / (grad_norm(causal) + 1e-12)).clamp(max=1)
    if not torch.isfinite(alpha):
        raise FloatingPointError("Gradient causal không hữu hạn.")
    for p, g, c in zip(params, gen, causal):
        p.grad = g + alpha*c
    mean = float(np.mean(distances))
    return baseline + cfg["rho"]*(mean-baseline), mean, alpha.item()


def train(folder, name, data, levels, cfg, codec, posterior, ref_post):
    seed_all(0)
    model = TabDDPM(levels, cfg["diffusion"]).to(data.device)
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"], weight_decay=0)
    dest = folder / name
    dest.mkdir(exist_ok=True)
    file = dest / "checkpoint.pt"
    start, baseline = 0, 0.
    if file.exists():
        state = torch.load(file, map_location="cpu", weights_only=True)
        model.load_state_dict(state["model"])
        opt.load_state_dict(state["optimizer"])
        start, baseline = state["step"], state["baseline"]
        print(f"{name} | nạp checkpoint bước {start}", flush=True)
        del state
    log_path = dest / "train.csv"
    if start and log_path.exists():
        with log_path.open(newline="") as fp:
            saved = [r for r in csv.reader(fp) if r and r[0].isdigit() and int(r[0]) <= start]
    else:
        saved = []
    print(f"{name} | {start}/{cfg['steps']}", flush=True)
    clock = perf_counter()
    with log_path.open("w", newline="") as fp:
        log = csv.writer(fp)
        log.writerow(["step", "lr", "loss_gen", "post_w1_update", "baseline", "alpha"])
        log.writerows(saved)
        for step in range(start+1, cfg["steps"]+1):
            # Cùng minibatch và nhiễu giữa hai phương pháp, kể cả sau khi resume.
            seed_all(step)
            lr = cfg["lr"]*(1 - (step-1)/cfg["steps"])
            opt.param_groups[0]["lr"] = lr
            opt.zero_grad(set_to_none=True)
            batch = data[torch.randint(len(data), (cfg["batch"],), device=data.device)]
            loss = model.loss(batch)
            if not torch.isfinite(loss):
                raise FloatingPointError(f"Loss không hữu hạn tại {step}")
            loss.backward()
            dist = alpha = ""
            if name == METHODS[1] and step > cfg["warmup"] and step % cfg["interval"] == 0:
                baseline, dist, alpha = penalize(model, codec, posterior, ref_post, cfg, baseline, step)
            opt.step()
            log.writerow([step, lr, loss.item(), dist, baseline, alpha])
            if step == 1 or step % 50 == 0 or dist != "" or step == cfg["steps"]:
                elapsed = perf_counter() - clock
                print(f"{name} | {step}/{cfg['steps']} ({step/cfg['steps']:.1%}) "
                      f"| loss={loss.item():.5f} | W1={dist} | {elapsed:.0f}s", flush=True)
                fp.flush()
            if step % cfg["checkpoint"] == 0 or step == cfg["steps"] or dist != "":
                tmp = file.with_suffix(".tmp")
                torch.save(dict(model=model.state_dict(), optimizer=opt.state_dict(),
                                baseline=baseline, step=step), tmp)
                tmp.replace(file)
    return model.eval()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=["quick", "paper"], default="quick")
    parser.add_argument("--scenario", choices=["all", "main", *SCENARIOS], default="linear_m2")
    parser.add_argument("--device", choices=["cuda", "cpu"], default="cuda")
    parser.add_argument("--cap", type=float, default=1.)
    args = parser.parse_args()
    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA chưa sẵn sàng. Kiểm tra cài đặt PyTorch theo README.")
    if not np.isfinite(args.cap) or args.cap <= 0:
        parser.error("--cap phải dương và hữu hạn")
    cfg = dict(PAPER if args.profile == "paper" else QUICK, cap=args.cap)
    selected = {"main": MAIN, "all": tuple(SCENARIOS)}.get(args.scenario, (args.scenario,))
    device = torch.device(args.device)
    print("Thiết bị", torch.cuda.get_device_name() if device.type == "cuda" else "CPU", flush=True)
    loans = read_loans()
    root = ROOT / "outputs" / f"{args.profile}_{device.type}_cap{args.cap:g}"
    root.mkdir(parents=True, exist_ok=True)
    print("Kết quả", root, flush=True)
    posterior = Posterior(device, cfg["draws"])
    for scenario in selected:
        print(f"\n{scenario} | ATE thật {SCENARIOS[scenario]} | tính CausalPFN tham chiếu", flush=True)
        folder = root / scenario
        folder.mkdir(exist_ok=True)
        raw, levels = reference(loans, scenario)
        codec = Codec(raw)
        data = codec.encode(raw, device)
        info = dict(cfg, scenario=scenario, levels=levels, training_seed=0, data_seed=42,
                    reference_sha256=hashlib.sha256(raw.tobytes()).hexdigest())
        config = folder / "config.json"
        if config.exists() and json.loads(config.read_text(encoding="utf-8")) != info:
            raise ValueError(f"Cấu hình hoặc dữ liệu đã đổi. Hãy lưu riêng thư mục {folder}.")
        config.write_text(json.dumps(info, indent=2), encoding="utf-8")
        ref_path = folder / "reference_posterior.npy"
        seed_all(0)
        if ref_path.exists():
            ref_post = np.load(ref_path)
        else:
            ref_post = posterior(raw)
            np.save(ref_path, ref_post)
        for name in METHODS:
            model = train(folder, name, data, levels, cfg, codec, posterior, ref_post)
            if not (folder / name / "summary.json").exists():
                evaluate(folder, name, scenario, model, codec, raw, ref_post,
                         posterior, levels, cfg, seed_all)
            del model
            aggregate(root)
        figure(folder, scenario, ref_post)
    print("Hoàn tất", root)


if __name__ == "__main__":
    main()
