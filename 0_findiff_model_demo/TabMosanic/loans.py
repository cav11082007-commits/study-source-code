"""Read B_train and B_test_main without fitting anything to test rows."""
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.model_selection import train_test_split
from train import ROOT

DATA = ROOT / "B_cutoff_v1-20261225T083728Z-1-002"
NUM = ["fico", "dti", "ltv", "unemp_l1", "hpi_g4_l1", "mort_rate_l1", "elapsed_quarters"]
CAT = ["state"]


def subset(x, limit, seed, stratified=True):
    if not limit or len(x) <= limit:
        return x
    y = x[:, -1]
    _, counts = np.unique(y, return_counts=True)
    strat = y if stratified and counts.min() >= 2 and len(x)-limit >= len(counts) else None
    return train_test_split(x, train_size=limit, random_state=seed, stratify=strat)[0]


def read_split(split, label):
    files = sorted(DATA.glob(f"B_cutoff_v1/*/candidate/*/*/{split}.parquet"))
    if len(files) != 172:
        raise ValueError(f"Expected 172 files for {split}, got {len(files)} in {DATA}")
    cols = ["loan_id", "quarter", *NUM, *CAT, label]
    parts = []
    for i, path in enumerate(files, 1):
        with pq.ParquetFile(path) as pf:
            table = pf.read(columns=cols)
            if set(cols) != set(table.column_names):
                raise ValueError(f"Missing columns in {path}")
            parts.append(table.to_pandas(ignore_metadata=True))
        if i % 50 == 0 or i == len(files):
            print(f"{split} | {i}/{len(files)} files", flush=True)
    df = pd.concat(parts, ignore_index=True)
    df = df.dropna(subset=["loan_id", "quarter", label]).drop_duplicates(["loan_id", "quarter"])
    df = df.set_index(["loan_id", "quarter"])
    return df.replace([np.inf, -np.inf], np.nan)


def load_data(label, limit):
    train = read_split("B_train", label)
    test = read_split("B_test_main", label)
    overlap = test.index.isin(train.index)
    test = test.loc[~overlap]
    print(f"Loan-quarter rows | train {len(train):,} | test {len(test):,} | overlap removed {overlap.sum()}")
    if not len(test) or len(train) < 4:
        raise ValueError("Insufficient distinct loan-quarter records.")
    values = sorted(train["state"].dropna().unique().tolist())
    if not 1 <= len(values) <= 200:
        raise ValueError("state must have 1–200 categories.")
    levels = np.array([0]*len(NUM)+[len(values), 2], dtype=np.int64)
    names = NUM + CAT + [label]
    def encode(frame):
        frame = frame.copy()
        frame["state"] = frame["state"].map({v: i for i, v in enumerate(values)})
        x = frame[names].to_numpy(dtype=np.float32, na_value=np.nan)
        if not np.isin(x[:, -1], [0, 1]).all():
            raise ValueError("Expected binary event labels.")
        return x
    a, b = subset(encode(train), limit, 41), subset(encode(test), limit, 42)
    if np.isnan(a).all(axis=0).any():
        raise ValueError("An entire training column is missing. Increase --limit.")
    print("Selected", len(a), len(b), "| positive labels", int(a[:, -1].sum()), int(b[:, -1].sum()))
    return a, b, levels, names, values


def save_table(path, data, names, values):
    frame = pd.DataFrame(data, columns=names)
    frame["state"] = frame["state"].map(dict(enumerate(values)))
    frame.to_csv(path, index=False)
