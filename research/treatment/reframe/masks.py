"""Apply each real sparse profile's missing genes to other compounds with full scores."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from common import HERE, read, save
from response import opposition, unpack


def safe(a, b):
    return a / b if b else np.nan


def wilson(success, n):
    if n == 0:
        return np.nan
    z = 1.959963984540054
    p = success / n
    return (
        p + z * z / (2 * n) - z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    ) / (1 + z * z / n)


def summary(yhat, y):
    hits = int(y.sum())
    found = int((y & yhat).sum())
    n = int(yhat.sum())
    return {
        "positives": hits,
        "recovered": found,
        "missed": hits - found,
        "false_alarms": n - found,
        "sensitivity": safe(found, hits),
        "precision": safe(found, n),
        "recall_low": wilson(found, hits),
        "precision_low": wilson(found, n),
    }


def cut(a):
    return max(0.05, np.quantile(a, 0.9))


def test_mask(mask, v, dense, m, exclude):
    n = mask.sum()
    x, q = opposition(m[:, mask], v[mask])
    valid = (
        (10 * q >= 9 * n)
        & (q >= 70)
        & np.isfinite(x)
        & (dense.family != exclude).to_numpy()
    )
    g = dense.iloc[np.flatnonzero(valid)]
    if len(g) < 100:
        return {"n": len(g)}
    x = x[valid]
    f = g.fold.to_numpy()
    y = g.direct.to_numpy()
    truth = np.zeros(len(g), bool)
    short = truth.copy()
    simple = truth.copy()
    for k in range(5):
        te = f == k
        a, b = cut(y[~te]), cut(x[~te])
        if not np.any(te):
            raise ValueError("Family fold missing")
        truth[te] = y[te] > a
        short[te] = x[te] > b
        simple[te] = x[te] > a
    order = np.argsort(-x, kind="stable")
    top = np.argsort(-y, kind="stable")
    overlap = len(set(order[:10]) & set(top[:10]))
    data = {
        "n": len(y),
        "cut_full": cut(y),
        "cut_short": cut(x),
        "rho": np.corrcoef(rankdata(x), rankdata(y))[0, 1],
        "overlap": overlap,
    }
    data.update(summary(short, truth))
    data.update({"fixed_" + k: v for k, v in summary(simple, truth).items()})
    return data


def evaluate(part, base, v, m):
    x, a, z, _ = unpack(part)
    if not np.allclose(a.direct.to_numpy(), v, equal_nan=True):
        raise ValueError("Directions changed")
    v_ok = np.isfinite(v)
    z = z[:, v_ok]
    x = x.copy()
    seen = np.isfinite(z)
    meta = read(HERE / (part + "_ids.csv"))
    if not np.array_equal(seen.sum(1), meta.genes) or not meta.CID.equals(x.CID):
        raise ValueError("Wrong mask")
    x = x[~meta.eligible]
    rows = []
    for i, r in x.iterrows():
        match = seen[i]
        item = r.to_dict()
        item["genes"] = int(match.sum())
        stats = test_mask(match, v[v_ok], base, m[:, v_ok], r.family)
        item.update(stats)
        item["meets"] = bool(
            item["genes"] >= 300
            and item["n"] >= 250
            and item.get("positives", 0) >= 20
            and item.get("sensitivity", 0) >= 0.80
            and item.get("precision", 0) >= 0.80
        )
        item["strict"] = bool(
            item["meets"]
            and item["recall_low"] >= 0.60
            and item["precision_low"] >= 0.60
        )
        item["partial"] = meta.loc[i, "partial"]
        item["estimate"] = (
            float(item["partial"] > item["cut_short"]) if item["meets"] else np.nan
        )
        rows.append(item)
    return pd.DataFrame(rows)


def main(check):
    x, a, y, _ = unpack("development")
    rows = read(HERE / "development_ids.csv")
    assert rows.CID.equals(x.CID)
    chosen = (
        rows[rows.eligible]
        .sort_values(["key", "genes", "CID"], ascending=[True, False, True])
        .drop_duplicates("key")
    )
    matrix = y[chosen.index]
    values = chosen.reset_index(drop=True)
    np.testing.assert_allclose(
        values.direct, opposition(matrix, a.direct)[0], atol=1e-14
    )
    for part in ["development", "listed"]:
        result = evaluate(part, values, a.direct.to_numpy(), matrix)
        if part == "listed":
            old = read(HERE.parent / "repurpose/assays.csv").query("role=='listed'")
            result = result.merge(
                old[["key", "target", "target_call"]],
                on="key",
                how="left",
                validate="m:1",
            )
        save("missing_" + part + ".csv", result, check)
        print(
            part,
            len(result),
            "pass",
            result.meets.sum(),
            "strict",
            result.strict.sum(),
            "positive",
            result.estimate.sum(),
        )
        print(
            result[["genes", "n", "sensitivity", "precision", "rho", "overlap"]]
            .median()
            .round(3)
            .to_dict()
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
