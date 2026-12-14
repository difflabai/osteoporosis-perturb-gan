"""Exploratory sensitivity to using the same three vehicle arrays for both contrasts."""

import argparse
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
import pandas as pd

from evaluate import HERE, OBS, arrays, cosine, response, save


def no_reuse(x):
    # Keep all active arrays. Give one contrast one vehicle, the other
    # contrast two. Include every such allocation and both directions.
    drugs = [x[:, i : i + 3].mean(axis=1) for i in (3, 6)]
    values = []
    for k in (1, 2):
        for first in combinations(range(3), k):
            second = tuple(sorted(set(range(3)) - set(first)))
            a = drugs[0] - x[:, first].mean(axis=1)
            b = drugs[1] - x[:, second].mean(axis=1)
            values.append(cosine(a, b))
    return np.array(values)


def concordance(x, control):
    # Independent array indices within the same arm. Repeated arrays can
    # share material and cannot be counted as independent donors.
    result = []
    for a, b in combinations(range(x.shape[1]), 2):
        for left, right in permutations(range(3), 2):
            result.append(
                cosine(x[:, a] - control[:, left], x[:, b] - control[:, right])
            )
    return np.array(result)


def table(measured):
    pred = pd.read_csv(HERE / "predicted.csv.gz", index_col="gene")
    df = measured.loc[pred.index.intersection(measured.index)]
    shared = cosine(response(df, 0), response(df, 1))
    x = df.to_numpy()
    separate = no_reuse(x)
    rows = []
    for method, values in [
        ("same_three", np.array([shared])),
        ("disjoint_1_and_2", separate),
        ("disjoint_within_" + OBS[0], concordance(x[:, 3:6], x[:, :3])),
        ("disjoint_within_" + OBS[1], concordance(x[:, 6:], x[:, :3])),
    ]:
        rows.append(
            {
                "arm": method,
                "contrasts": len(values),
                "minimum": values.min(),
                "mean": values.mean(),
                "median": np.median(values),
                "maximum": values.max(),
                "positive": (values > 0).sum(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("study", type=Path)
    ap.add_argument("platform", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    df = table(arrays(args.study, args.platform))
    print(df.to_string(index=False))
    save({"control_sensitivity": df}, args.write)
