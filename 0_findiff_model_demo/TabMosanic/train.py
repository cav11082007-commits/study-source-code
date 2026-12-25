"""Pretrain on synthetic tables only. No loan data is read here."""
import csv
import math
import random
from pathlib import Path
import numpy as np
import torch
from model import Mosaic, objective
from prior import shape, batch

ROOT = Path(__file__).resolve().parent
# width, blocks, heads, tables per optimizer update, stage lengths
PROFILES = {"quick": (48, 2, 4, 1, (8, 4)),
            "local": (96, 4, 4, 4, (2000, 400)),
            "paper": (384, 12, 8, 256, (125000, 10000))}


def build(profile, device):
    return Mosaic(*PROFILES[profile][:3]).to(device)


def optimizers(net):
    matrix, rest = [], []
    for name, p in net.named_parameters():
        group = matrix if p.ndim == 2 and name.startswith("layers.") else rest
        group.append(p)
    return (torch.optim.Muon(matrix, lr=.0008, weight_decay=.01),
            torch.optim.AdamW(rest, lr=.00016, betas=(.9, .999), weight_decay=.01))


def schedule(stage, step, total):
    peak, fraction = (.0008, .01) if stage == 1 else (.0001, .02)
    warm = max(1, round(total*fraction))
    if step <= warm:
        return peak*step/warm
    return 1e-7 + (peak-1e-7)*.5*(1+math.cos(math.pi*(step-warm)/(total-warm)))


def pretrain(profile, device):
    folder = ROOT / "outputs" / profile
    folder.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(42)
    net = build(profile, device)
    print(f"TabMosaic {profile} | {sum(p.numel() for p in net.parameters()):,} parameters", flush=True)
    group, lengths = PROFILES[profile][3:]
    for stage, total in enumerate(lengths, 1):
        file = folder / f"stage{stage}.pt"
        opts = optimizers(net)
        start = 0
        if file.exists():
            state = torch.load(file, map_location="cpu", weights_only=True)
            net.load_state_dict(state["net"])
            for opt, saved in zip(opts, state["opts"]):
                opt.load_state_dict(saved)
            start = state["step"]
            del state
        print(f"Stage {stage}/2 | {start}/{total}", flush=True)
        if start >= total:
            continue
        ramp = max(1, total//4)
        history = folder / f"loss_stage{stage}.csv"
        old = []
        if start and history.exists():
            with history.open(newline="") as f:
                old = [r for r in csv.reader(f) if r and r[0].isdigit() and int(r[0]) <= start]
        with history.open("w", newline="") as f:
            log = csv.writer(f)
            log.writerow(["step", "loss", "lr", "gradient_norm"])
            log.writerows(old)
            for step in range(start+1, total+1):
                seed = stage*1000000+step
                torch.manual_seed(seed)
                np.random.seed(seed)
                random.seed(seed)
                lr = schedule(stage, step, total)
                for opt, factor in zip(opts, (1., .2)):
                    opt.zero_grad(set_to_none=True)
                    opt.param_groups[0]["lr"] = lr*factor
                avg = 0.
                for j in range(group):
                    if j % 4 == 0:
                        dims = shape(stage, profile)
                    inputs = batch(dims, stage, step, ramp, device)
                    with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device.type=="cuda"):
                        loss = objective(net, *inputs)/group
                    loss.backward()
                    avg += loss.item()
                    if group >= 16 and (j+1) % 16 == 0:
                        print(f"Stage {stage} | step {step} | tables {j+1}/{group}", flush=True)
                norm = torch.nn.utils.clip_grad_norm_(net.parameters(), 10, error_if_nonfinite=True)
                for opt in opts:
                    opt.step()
                log.writerow([step, avg, lr, norm.item()])
                if step == 1 or step % 10 == 0 or total <= 10 or step == total:
                    print(f"Stage {stage} | {step}/{total} ({step/total:.1%}) | loss {avg:.5g}", flush=True)
                    f.flush()
                if step == total or step % (5 if profile=="paper" else 50) == 0:
                    temp = file.with_suffix(".tmp")
                    torch.save(dict(net=net.state_dict(), step=step,
                                    opts=[opt.state_dict() for opt in opts]), temp)
                    temp.replace(file)
    return net.eval()


def load_net(profile, device):
    file = ROOT / "outputs" / profile / "stage2.pt"
    if not file.exists():
        raise FileNotFoundError(f"Missing {file}. Run --task train first.")
    state = torch.load(file, map_location="cpu", weights_only=True)
    if state["step"] != PROFILES[profile][-1][1]:
        raise ValueError("Stage 2 unfinished. Resume with --task train.")
    net = build(profile, device)
    net.load_state_dict(state["net"])
    return net.eval()
