"""TabICL v2 graph prior, two changes from TabMosaic §4.2."""
import math
import numpy as np
import torch
from scipy.stats import rankdata
from sklearn.preprocessing import QuantileTransformer


class Scale:
    """Fit only on visible numerical context. NaNs never enter the empirical CDF."""
    def __init__(self, context, levels):
        self.transforms = {}
        for j in np.flatnonzero(levels == 0):
            obs = context[np.isfinite(context[:, j]), j]
            if len(obs):
                self.transforms[j] = QuantileTransformer(
                    n_quantiles=min(1000, len(obs)), output_distribution="normal",
                    random_state=0).fit(obs[:, None])

    def apply(self, x, inverse=False):
        result = x.astype(np.float32, copy=True)
        for j, trans in self.transforms.items():
            valid = np.isfinite(x[:, j])
            if valid.any():
                fn = trans.inverse_transform if inverse else trans.transform
                result[valid, j] = fn(x[valid, j, None]).ravel()
        return result


def graph_table(rows, features):
    from tabicl.prior.graph_lib._base import Context, DatasetProperties
    from tabicl.prior.graph_lib._config import PriorConfig
    from tabicl.prior.graph_lib._dataset import RandomDataset
    from tabicl.prior.graph_lib._properties import sample_categorical_sizes
    from tabicl.prior._dataset import should_filter

    config = PriorConfig(min_n_nodes=2, max_n_nodes=32, use_corrected_cat_sizes=True,
                         use_corrected_cat_meta_sampling=True, filter_unpredictable_graphs=True,
                         filter_unpredictable_datasets=True)
    classification = np.random.rand() < .5
    for _ in range(100):
        ctx = Context(config=config, device="cpu")
        sizes = sample_categorical_sizes(features, ctx, max_cat_size=200)
        label = 0
        if classification:
            while not label:
                label = sample_categorical_sizes(1, ctx, max_cat_size=200)[0]
        prop = DatasetProperties(n_train=rows, n_test=0, cat_sizes={"x": sizes, "y": [label]})
        data = RandomDataset(ctx).sample(prop).get_concat_tensors()
        blocks, levels = [], []
        for key in ("x_num", "x_cat", "y_num", "y_cat"):
            if key not in data or data[key] is None:
                continue
            block = data[key].reshape(rows, -1).float()
            if key.endswith("cat"):
                for j in range(block.size(1)):
                    _, ids = torch.unique(block[:, j], return_inverse=True)
                    levels.append(int(ids.max())+1)
                    blocks.append(ids.float()[:, None])
            else:
                blocks.append(block)
                levels.extend([0]*block.size(1))
        raw = torch.cat(blocks, 1)
        if not raw.isfinite().all() or raw[:, -1].unique().numel() < 2:
            continue
        if should_filter(raw[:, :-1], raw[:, -1], config, is_classif=classification):
            continue
        return raw.numpy(), np.array(levels, dtype=np.int64)
    raise RuntimeError("TabICL rejected 100 consecutive tables.")


def hide_context(x, rate):
    r = np.random
    rho = r.uniform(0, rate)
    pattern = r.choice(3, p=[.5, .3, .2])
    mechanism = r.choice(3, p=[.5, .25, .25])
    prob = np.full(x.shape, rho)
    if pattern:
        q = r.uniform(.5, 1.)
        shape = (1, x.shape[1]) if pattern == 1 else (len(x), 1)
        prob[:] = (r.rand(*shape) < rho/q)*q
    if mechanism:
        ranks = (rankdata(x, axis=0)-.5)/len(x) - .5
        driver = r.randint(x.shape[1])
        tilt = ranks[:, [driver]] if mechanism == 1 else ranks
        prob += 2*r.rand()*np.minimum(prob, 1-prob)*tilt
        if mechanism == 1:
            prob[:, driver] = 0.
    x[r.rand(*x.shape) < prob] = np.nan


def log_uniform(lo, hi):
    return int(round(math.exp(np.random.uniform(math.log(lo), math.log(hi)))))


def shape(stage, profile):
    if profile != "paper":
        return (96 if stage == 1 else log_uniform(96, 192), log_uniform(4, 12))
    if stage == 1:
        return 1024, log_uniform(1, 100)
    n = log_uniform(400, 10240)
    return n, log_uniform(4, min(200, 250000//n))


def batch(dims, stage, step, ramp, device):
    raw, levels = graph_table(*dims)
    split = int(len(raw) * (np.random.uniform(.3, .9) if stage == 1 else .8))
    if stage == 2:
        hide_context(raw[:split], .2*min(1, step/ramp))
    scale = Scale(raw[:split], levels)
    data = scale.apply(raw)
    target = np.random.rand(*data[split:].shape) < (1 if np.random.rand() < .4 else np.random.rand())
    if not target.any():
        target.flat[np.random.randint(target.size)] = True
    tensors = [torch.as_tensor(v, device=device) for v in (data[:split], data[split:], levels, target)]
    return (*tensors, np.random.uniform(.001, .999), 1 if stage == 1 else 4)
