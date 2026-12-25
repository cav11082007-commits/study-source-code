"""Đánh giá theo Bảng 1, Bảng 5 và Hình 2."""
import csv
import json
import numpy as np
from scipy.spatial.distance import jensenshannon
from scipy.stats import wasserstein_distance
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from experiment import COLUMNS, SCENARIOS, MAIN

METHODS = ("TabDDPM", "Causal-TabDDPM")


def metrics(ref, syn, real_post, post, levels):
    js = []
    for j, k in enumerate(levels[:-1], 26):
        hist = [np.bincount(a[:, j].astype(int), minlength=k) for a in (ref, syn)]
        js.append(jensenshannon(*hist))
    def corr(a):
        z = a.astype(float)
        z -= z.mean(0)
        z /= np.maximum(np.linalg.norm(z, axis=0), 1e-12)
        return z.T @ z
    return dict(num_w1=np.mean([wasserstein_distance(ref[:, i], syn[:, i]) for i in range(25)]),
                cat_js=np.mean(js), t_tvd=abs(float(ref[:, -1].mean() - syn[:, -1].mean())),
                y_w1=wasserstein_distance(ref[:, 25], syn[:, 25]),
                corr_l2=np.linalg.norm(corr(ref)-corr(syn)),
                post_w1=np.abs(real_post-post).mean(),
                mean_gap=abs(real_post.mean()-post.mean()), ate=post.mean())


def save_csv(file, rows):
    with file.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def evaluate(folder, name, scenario, model, codec, ref, ref_post, posterior, levels, cfg, seed_all):
    path = folder / name
    path.mkdir(exist_ok=True)
    records, samples = [], []
    for seed in range(10000, 10000 + cfg["repeats"]):
        print(f"  {name} | Đánh giá {seed-9999}/{cfg['repeats']}", flush=True)
        seed_all(seed)
        syn = codec.decode(model.sample(cfg["eval_rows"])[0])
        post = posterior(syn)
        samples.append(post)
        records.append(dict(seed=seed, **metrics(ref, syn, ref_post, post, levels)))
        np.savetxt(path / f"synthetic_{seed}.csv", syn, delimiter=",", fmt="%.9g",
                   header=",".join(COLUMNS), comments="")
    save_csv(path / "metrics.csv", records)
    np.save(path / "posterior.npy", samples)
    truth = SCENARIOS[scenario]
    errors = np.array([r["ate"] for r in records]) - truth
    summary = dict(scenario=scenario, method=name, true_ate=truth, ref_ate=float(ref_post.mean()))
    for key in records[0]:
        if key != "seed":
            vals = [d[key] for d in records]
            summary[key] = float(np.mean(vals))
            summary[key+"_sd"] = float(np.std(vals, ddof=1))
    summary.update(mae=float(np.abs(errors).mean()), rmse=float(np.sqrt(np.mean(errors**2))))
    (path / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def figure(folder, scenario, real):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharex=True, sharey=True)
    posts = [np.load(folder / m / "posterior.npy") for m in METHODS]
    edges = np.histogram_bin_edges(np.concatenate([real] + [p.ravel() for p in posts]), bins=65)
    for ax, name, post in zip(axes, METHODS, posts):
        for dist, label, color in [(real, "Reference", "#167763"),
                                   (post.ravel(), "Synthetic (pooled)", "#cc6b32")]:
            ax.hist(dist, bins=edges, density=True, alpha=.52, color=color, label=label)
        ax.axvline(SCENARIOS[scenario], ls="--", color="black", label="True ATE")
        ax.set(title=name, xlabel="ATE")
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Density")
    fig.suptitle(f"B_train  /  {scenario}")
    fig.tight_layout()
    fig.savefig(folder / "figure2.png", dpi=180)
    plt.close(fig)


def aggregate(root):
    table1, table5 = [], []
    for scenario in SCENARIOS:
        for name in METHODS:
            path = root / scenario / name / "summary.json"
            if not path.exists():
                continue
            stats = json.loads(path.read_text(encoding="utf-8"))
            table5.append({k: stats[k] for k in ("scenario", "true_ate", "method", "ate",
                           "ate_sd", "mae", "rmse", "post_w1")})
            if scenario in MAIN:
                table1.append({k: v for k, v in stats.items()
                               if k not in ("ate", "ate_sd", "mae")})
    if table1:
        save_csv(root / "table1.csv", table1)
    if table5:
        save_csv(root / "table5.csv", table5)
