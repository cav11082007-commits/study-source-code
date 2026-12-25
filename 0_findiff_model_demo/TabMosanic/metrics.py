"""Loan benchmark. Missing scores are reported as NaN rather than zero."""
import numpy as np
from scipy.stats import wasserstein_distance
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics import roc_auc_score


def imputation(real, filled, mask, levels):
    out = {}
    for kind, cols in (("rmse", levels == 0), ("misclassification", levels > 0)):
        cells = mask & cols
        if not cells.any():
            out[kind] = np.nan
        elif kind == "rmse":
            scale = np.nanmax(real, 0)-np.nanmin(real, 0)
            err = (real-filled)/np.where(scale>0, scale, 1.)
            out[kind] = np.sqrt(np.mean(err[cells]**2))
        else:
            out[kind] = np.mean(real[cells] != filled[cells])
        out[kind+"_cells"] = int(cells.sum())
    return out


def fill_values(x, levels):
    return np.array([np.nanmedian(col) if not k else
                     np.bincount(col[np.isfinite(col)].astype(int), minlength=k).argmax()
                     for col, k in zip(x.T, levels)])


def geometry(a, b):
    # Empirical alpha-precision / beta-recall in scaled input space.
    if min(len(a), len(b)) < 2:
        return np.nan, np.nan, np.nan
    ar = NearestNeighbors(n_neighbors=2).fit(a)
    spacing = ar.kneighbors(a)[0][:, 1]
    dist, ids = NearestNeighbors(n_neighbors=1).fit(b).kneighbors(a)
    d, idx = ar.kneighbors(b, n_neighbors=1)
    authenticity = np.mean(d[:, 0] > spacing[idx[:, 0]])
    grid = np.linspace(0, 1, 30)
    center = a.mean(0)
    real_r = np.quantile(np.linalg.norm(a-center, axis=1), grid)
    fake_dist = np.linalg.norm(b-center, axis=1)
    near = np.linalg.norm(b[ids[:, 0]]-b.mean(0), axis=1)
    pre = np.array([(fake_dist <= r).mean() for r in real_r])
    rec = np.array([((dist[:, 0] <= spacing) & (near <= r)).mean() for r in np.quantile(near, grid)])
    return 1-2*np.abs(pre-grid).mean(), 1-2*np.abs(rec-grid).mean(), authenticity


def predict_scores(a, b, test, scoring):
    constructors = [ExtraTreesClassifier]
    if scoring == "paper":
        from lightgbm import LGBMClassifier
        from catboost import CatBoostClassifier
        from tabpfn import TabPFNClassifier
        constructors = [LGBMClassifier, lambda: CatBoostClassifier(verbose=False, allow_writing_files=False),
                        TabPFNClassifier]
    def fit(factory, x):
        if np.unique(x[:, -1]).size < 2:
            return None
        return factory().fit(x[:, :-1], x[:, -1].astype(int))

    utility, consistency, auc_real, auc_synth = [], [], [], []
    for factory in constructors:
        base = fit(factory, a)
        if base is None:
            break
        def agreement(data):
            return np.mean(base.predict(data[:, :-1]).reshape(-1) == data[:, -1])
        acc = agreement(test)
        if acc > 0:
            consistency.append(agreement(b)/acc)
        if np.unique(test[:, -1]).size < 2:
            continue
        synth = fit(factory, b)
        if synth is None:
            continue
        def auc(est):
            return roc_auc_score(test[:, -1], est.predict_proba(test[:, :-1])[:, 1])
        r, s = auc(base), auc(synth)
        auc_real.append(r)
        auc_synth.append(s)
        if r > 0:
            utility.append(s/r)
        del synth, base
    def mean(vals):
        return float(np.mean(vals)) if vals else np.nan
    return dict(auc_real=mean(auc_real), auc_synthetic=mean(auc_synth),
                utility=mean(utility), label_consistency=mean(consistency))


def generation(real, syn, test, levels, scoring, conditional):
    stats = {}
    if not np.isfinite(syn).all():
        raise ValueError("Synthetic output contains invalid values.")
    fill = fill_values(real, levels)
    a, b, c = [np.where(np.isnan(x), fill, x).astype(float) for x in (real, syn, test)]
    ranges = np.ptp(a, axis=0)
    ranges[ranges == 0] = 1.
    w1, tv = [], []
    for j, k in enumerate(levels):
        observed = real[np.isfinite(real[:, j]), j]
        if k:
            def freq(col):
                return np.bincount(col.astype(int), minlength=k)/len(col)
            tv.append(.5*np.abs(freq(observed)-freq(b[:, j])).sum())
        else:
            w1.append(wasserstein_distance(observed, b[:, j])/ranges[j])
    def corr(x):
        x = x-x.mean(0)
        x /= np.maximum(np.linalg.norm(x, axis=0), 1e-10)
        return x.T @ x
    diff = np.abs(corr(a)-corr(b))
    stats.update(num_w1=np.mean(w1), cat_tv=np.mean(tv),
                 corr_mae=diff[np.triu_indices(len(levels), 1)].mean())
    stats.update(predict_scores(a, b, c, scoring))
    rng = np.random.default_rng(17)
    def prepared(x):
        x = x[rng.choice(len(x), min(len(x), 8192), replace=False)]/ranges
        return x[:, :-1] if conditional else x
    if conditional:
        stats["label_agreement"] = np.mean(a[:, -1] == b[:, -1])
        scores = [geometry(prepared(a[a[:, -1]==k]), prepared(b[b[:, -1]==k])) for k in (0, 1)]
        vals = np.mean(scores, axis=0)
    else:
        vals = geometry(prepared(a), prepared(b))
    stats.update(zip(("alpha_precision", "beta_recall", "authenticity"), vals))
    return stats
