"""Use the existing donor splits to forecast mature activity without loading an outcome."""

import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import torch

HERE = Path(__file__).resolve().parent
MODELS = HERE.parent / "current_v17"
sys.path.insert(0, str(MODELS))
from diagnose import directions, weights
from inputs import GROUPS, get_data, spaces
from v17 import configuration

CORE = ("v17", "empirical", "CTSK", "ACP5", "markers")
ALL = CORE + ("genes", "variable")
FILES = pd.read_csv(HERE / "sources.csv").set_index("name")


def source(folder, name):
    path = folder / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == FILES.loc[name, "sha256"], (
        name
    )
    return pd.read_csv(path, sep="\t")


def download(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for name, r in FILES.iterrows():
        file = folder / name
        if not file.exists():
            res = requests.get(r.url, timeout=(15, 120))
            res.raise_for_status()
            assert hashlib.sha256(res.content).hexdigest() == r.sha256
            file.write_bytes(res.content)
        assert hashlib.sha256(file.read_bytes()).hexdigest() == r.sha256


def record(label, table, write):
    p = HERE / (label + ".csv")
    body = table.to_csv(index=False, float_format="%.10g")
    if write:
        p.write_text(body)
    elif body != p.read_text():
        raise ValueError("Different result in " + label)


def groups():
    for i, g in enumerate(GROUPS):
        test = np.array(g) - 1
        train = np.setdiff1d(np.arange(8), test)
        yield "fold" + str(i), train, test


def standard(x, train):
    std = x[train].std(ddof=1)
    return (x - x[train].mean()) / std if std > 1e-12 else np.zeros(len(x))


def coefficient(x, train, test):
    """Map the training outcomes linearly to held predictions. Intercept unpenalized."""
    x = np.asarray(x).reshape(len(x), -1)
    assert not set(train) & set(test)
    x = x - x[train].mean(axis=0)
    a, b = x[train], x[test]
    k = a @ a.T
    s = np.diag(k).mean()
    base = np.ones((len(test), len(train))) / len(train)
    if s <= 1e-14:
        return base
    h = np.linalg.solve(k / s + np.eye(len(k)), a @ b.T / s).T
    coef = base + h - h.mean(axis=1, keepdims=True)
    np.testing.assert_allclose(coef.sum(1), 1.0, atol=1e-9)
    return coef


def data(folder, bone):
    original = source(folder, "RNAcounts_Differentiation.txt")
    current = pd.read_csv(bone / "GSE246769_RNAcounts_Differentiation.txt.gz", sep="\t")
    pd.testing.assert_frame_equal(original, current, check_exact=True)
    torch.set_num_threads(1)
    configuration()
    m, meta = get_data(bone)
    keep = meta.day.eq(9)
    x = m.loc[keep].set_axis(meta.loc[keep, "donor"]).sort_index()
    assert x.index.tolist() == list(range(1, 9))
    d, _, _ = directions(bone)
    pd.testing.assert_frame_equal(
        d, pd.read_csv(MODELS / "directions.csv"), rtol=1e-7, atol=1e-9
    )
    z = {}
    for (fold, tr, te), space in zip(groups(), spaces(bone), strict=True):
        assert fold == space.name and set(space.test) == set(te + 1)
        assert set(space.train) == set(tr + 1)
        raw = {key: x[v.index].values @ v.values for key, v in weights(d, fold).items()}
        raw.update(
            {
                "CTSK": x.CTSK.to_numpy(),
                "ACP5": x.ACP5.to_numpy(),
                "markers": x[["CTSK", "ACP5"]].mean(axis=1).to_numpy(),
                "genes": x.values,
                "variable": x[space.genes].values,
            }
        )
        assert raw["variable"].shape == (8, 256)
        z[fold] = raw
    return x, z


def linear_map(z, method, omit=None):
    # Each nonzero coefficient must be on a training label of the corresponding fit.
    a = np.zeros((8, 8))
    for fold, tr, te in groups():
        tr = tr[tr != omit]
        te = te[te != omit]
        a[np.ix_(te, tr)] = (
            1 / len(tr) if method == "mean" else coefficient(z[fold][method], tr, te)
        )
    assert not a.diagonal().any()
    if omit is not None:
        assert not a[omit].any() and not a[:, omit].any()
    return a


def fixed(z, key):
    assert key in CORE
    x = np.zeros(8)
    for fold, tr, te in groups():
        x[te] = standard(z[fold][key], tr)[te]
    return x


def digest(x):
    return hashlib.sha256(
        ("\n".join(f"{q:.10g}" for q in x.ravel())).encode()
    ).hexdigest()


def receipt(z):
    rows = []
    for key in ("mean", *ALL):
        arr = linear_map(z, key)
        rows.append(
            {
                "predictor": key,
                "operator_hash": digest(arr),
                "ranking_hash": digest(fixed(z, key)) if key in CORE else "",
                "nonzero_labels": np.count_nonzero(arr),
                "largest_weight": abs(arr).max(),
            }
        )
    return pd.DataFrame(rows)


def main(args):
    if args.download:
        download(args.folder)
    x, z = data(args.folder, args.bone)
    frame = receipt(z)
    record("forecast", frame, args.write)
    print(
        "Matched all columns of original counts,",
        len(x),
        "day-nine samples,",
        len(x.columns),
        "genes",
    )
    print(
        frame[["predictor", "nonzero_labels", "largest_weight"]].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("bone", type=Path)
    p.add_argument("--download", action="store_true")
    p.add_argument("--write", action="store_true")
    main(p.parse_args())
