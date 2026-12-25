"""Held-out target sets, Section 5.4. Context never contains a test cell."""
import numpy as np
import pandas as pd
from scipy.special import expit
from metrics import fill_values, imputation
from loans import subset

CASES = ("MCAR10", "MCAR30", "MCAR50", "MCAR70", "MAR", "MNAR",
         "columns1", "columns2", "columns4")


def hide(case, x, levels, rng):
    eligible = np.isfinite(x)
    eligible[:, -1] = False
    if case.startswith("columns"):
        keep = np.zeros(x.shape[1], dtype=bool)
        keep[rng.choice(x.shape[1]-1, int(case[-1]), replace=False)] = True
        return eligible & keep
    if case.startswith("MCAR"):
        return eligible & (rng.random(x.shape) < int(case[4:])/100)
    # Calibrate a logistic intercept for expected 30% concealment.
    filled = np.where(np.isfinite(x), x, 0.).astype(float)
    z = (filled-filled.mean(0))/np.maximum(filled.std(0), 1e-6)
    if case == "MAR":
        driver = rng.choice(np.flatnonzero(levels == 0))
        eligible[:, driver] = False
        z = np.broadcast_to(z[:, [driver]], x.shape)
    if not eligible.any():
        return eligible
    lo, hi = -40., 40.
    for _ in range(35):
        mid = (lo+hi)/2
        if expit(z[eligible]+mid).mean() > .30:
            hi = mid
        else:
            lo = mid
    return eligible & (rng.random(x.shape) < expit(z+mid))


def benchmark(infer, net, train, test, levels, folder, args):
    records = []
    quick = args.profile == "quick"
    for seed in range(1 if quick else 3):
        rng = np.random.default_rng(seed)
        context = subset(train, 8192, seed)
        fill = fill_values(context, levels)
        for case in CASES:
            print(f"Target set {case} | seed {seed}", flush=True)
            mask = hide(case, test, levels, rng)
            query = np.where(mask, np.nan, test)
            pred = infer(net, context, query, levels, 4 if quick else 16,
                         2 if quick else 8, args.batch, True)
            base = np.where(np.isnan(query), fill, query)
            ref = imputation(test, base, mask, levels)
            scores = imputation(test, pred, mask, levels)
            key = "rmse" if scores["rmse_cells"] else "misclassification"
            ratio = scores[key]/ref[key] if ref[key] > 0 else np.nan
            records.append(dict(case=case, seed=seed, primary=key, relative_error=ratio,
                                baseline=ref[key], **scores))
            df = pd.DataFrame(records)
            df.to_csv(folder / "target_sets.csv", index=False, na_rep="NA")
            df.groupby("case", sort=False)[["relative_error"]].mean().to_csv(
                folder / "table1.csv", na_rep="NA")
