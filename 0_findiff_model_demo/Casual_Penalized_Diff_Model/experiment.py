"""Dữ liệu bán tổng hợp theo A.3.1 và toán tử ATE của CausalPFN."""
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import torch
from sklearn.preprocessing import QuantileTransformer

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "B_cutoff_v1-20261225T083728Z-1-002"
SCENARIOS = {"linear_m2": -2., "linear_1": 1., "sin_1": 1., "sin_5": 5.,
             "quad_1": 1., "quad_5": 5., "heterogeneous": 1.55}
MAIN = ("linear_m2", "quad_1", "heterogeneous")
FEATURES = ["fico", "dti", "ltv"]
# Thứ tự nội bộ: 25 X, Y, 5 C, W.
COLUMNS = FEATURES + [f"X{i}_sim" for i in range(4, 26)] + ["Y_sim"] + [
    f"C{i}_sim" for i in range(1, 6)] + ["W_sim"]


def read_loans():
    files = sorted(DATA.glob("B_cutoff_v1/*/candidate/*/*/B_train.parquet"))
    if len(files) != 172:
        raise ValueError(f"Cần 172 tệp B_train trong {DATA}, tìm thấy {len(files)}")
    loans = {}
    for path in files:
        with pq.ParquetFile(path) as pf:
            table = pf.read(columns=["loan_id", *FEATURES]).drop_null()
        ids = table["loan_id"].to_numpy()
        x = np.column_stack([table[k].to_numpy() for k in FEATURES]).astype(float)
        good = np.isfinite(x).all(axis=1)
        for key, row in zip(ids[good], x[good]):
            loans.setdefault(key, tuple(row))
    print(f"Đã đọc {len(files)} tệp, {len(loans):,} khoản vay hợp lệ", flush=True)
    if len(loans) < 2000:
        raise ValueError("Cần ít nhất 2.000 khoản vay khác nhau.")
    pool = np.array(list(loans.values()))
    return pool[np.random.default_rng(42).choice(len(pool), 2000, replace=False)]


def reference(loans, scenario):
    rng = np.random.default_rng(42)
    n = len(loans)
    if np.any(loans.std(0) == 0):
        raise ValueError("Có biến đầu vào không thay đổi.")
    real_z = (loans - loans.mean(0)) / loans.std(0)
    x = np.column_stack([real_z, rng.normal(size=(n, 22))])
    cats = rng.integers(3, size=(n, 5))
    coefficients = rng.normal(0, .5, size=(5, 3))
    cat_effect = coefficients[np.arange(5), cats].sum(1)
    w = rng.integers(2, size=n)
    noise = rng.normal(size=n)
    linear = x @ np.array([1, .5, -.5, .3, -.3] + [.2] * 20)
    sine = np.sin(x[:, 0]) + .5*x[:, 1] + .3*x[:, 2]
    effect = SCENARIOS[scenario]
    base = linear
    if scenario.startswith("quad"):
        base = linear + .5*x[:, 0]**2
    if scenario.startswith("sin") or scenario == "heterogeneous":
        base = sine
    if scenario == "heterogeneous":
        # C1 ban đầu đóng góp vào Y nhưng không quan sát. C1 mới là G.
        cats[:, 0] = rng.integers(2, size=n)
        effect = np.where(cats[:, 0] == 1, 3., .1)
    y = base + cat_effect + effect*w + noise
    x[:, :3] = loans
    raw = np.column_stack([x, y, cats, w]).astype(np.float32)
    levels = [2 if scenario == "heterogeneous" else 3, 3, 3, 3, 3, 2]
    return raw, levels


class Codec:
    def __init__(self, raw):
        self.qt = QuantileTransformer(n_quantiles=1000, output_distribution="normal",
                                      random_state=42).fit(raw[:, :26])

    def encode(self, raw, device):
        data = raw.copy()
        data[:, :26] = self.qt.transform(raw[:, :26])
        return torch.as_tensor(data, device=device)

    def decode(self, data):
        raw = data.cpu().numpy().copy()
        raw[:, :26] = self.qt.inverse_transform(raw[:, :26])
        if not np.isfinite(raw).all():
            raise FloatingPointError("Bảng sinh có NaN hoặc Inf.")
        return raw


class Posterior:
    def __init__(self, device, draws):
        from causalpfn import CATEEstimator

        class CachedEstimator(CATEEstimator):
            def load_model(self):
                if self.icl_model is None:
                    super().load_model()

        self.est = CachedEstimator(device=str(device), max_query_length=256,
                                   cache_dir=str(ROOT / ".pfn"))
        self.draws = draws

    @torch.no_grad()
    def __call__(self, raw):
        x = np.ascontiguousarray(np.column_stack([raw[:, :25], raw[:, 26:31]]))
        w, y = raw[:, -1].copy(), raw[:, 25].copy()
        if np.unique(w).size != 2:
            raise ValueError("Không có đủ hai nhóm W để tính ATE.")
        est = self.est.fit(x, w, y)
        # CausalPFN 0.1.5: giữ lại draws trước bước lấy phân vị trong
        # CATEEstimator._estimate_ate_cate_CI. X_train đã được biến đổi nếu cần.
        q = est.X_train
        _, samples = est._predict_cepo(
            X_context=q, t_context=est.t_train, y_context=est.y_train,
            X_query=np.concatenate([q, q]),
            t_query=np.repeat(np.array([0, 1], dtype=np.float32), len(q)),
            temperature=est.temperature, n_samples=self.draws)
        ate = samples[len(q):].mean(0, dtype=float) - samples[:len(q)].mean(0, dtype=float)
        if ate.shape != (self.draws,) or not np.isfinite(ate).all():
            raise ValueError("CausalPFN trả về mẫu ATE không hợp lệ.")
        return np.sort(ate)
