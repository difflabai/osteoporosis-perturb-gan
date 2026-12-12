"""Match cell totals and common-gene depth without using a treatment outcome."""

import argparse
import hashlib
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from counts import NEG, POS, QUALITY
from headers import files, save

SEED = 12506
DRAWS = 50


def row_sums(x):
    return np.asarray(x.sum(axis=1)).ravel()


def measures(x, genes):
    total = row_sums(x)
    assert total.min() > 0
    mt = row_sums(x[:, genes.str.startswith("MT-")]) / total
    return np.column_stack([total, np.diff(x.indptr), mt])


def technical(x, genes):
    m = measures(x, genes)
    total, n, mt = m.T

    def score(symbols):
        v = x[:, genes.isin(symbols)].toarray()
        return np.log1p(v * 10000 / total[:, None]).mean(axis=1)

    return {
        "log_cells": np.log(len(n)),
        "log_counts": np.log(np.median(total)),
        "detected": np.median(n),
        "mt_fraction": np.median(mt),
        "enrichment": (score(POS) - score(NEG)).mean(),
    }


def strata(metrics):
    """Per-bin matched counts across every file, blind to the labels."""
    for width in [1, 2, 4]:
        tables = []
        limits = np.array([100.0, 50.0, 0.05]) * width
        for m in metrics:
            bins = defaultdict(list)
            for i, key in enumerate(np.floor(m / limits).astype(int)):
                bins[tuple(key)].append(i)
            tables.append(bins)
        keys = sorted(set.intersection(*(set(a) for a in tables)))
        n = {k: min(len(a[k]) for a in tables) for k in keys}
        if sum(n.values()) >= 40:
            break
    if not n:
        raise ValueError("No overlapping depth bins")
    return tables, n, width


def thin_counts(x, rng, target):
    """Exact thinning without replacement. Count the selected molecules per gene."""
    data = np.zeros_like(x.data)
    for i in range(x.shape[0]):
        region = slice(x.indptr[i], x.indptr[i + 1])
        v = x.data[region]
        data[region] = rng.multivariate_hypergeometric(v, target, method="count")
    m = csr_matrix((data, x.indices.copy(), x.indptr.copy()), shape=x.shape)
    m.eliminate_zeros()
    assert (row_sums(m) == target).all()
    return m


def generate(folder, write):
    loc = folder / "local"
    meta = files(folder)
    with np.load(loc / "sums.npz") as z:
        assert (
            z["index_sha256"].item()
            == hashlib.sha256((folder / "index.csv").read_bytes()).hexdigest()
        )
        genes = pd.Index(z["genes"])
        sums = z["primary"]
    raw = []
    for k in range(len(meta)):
        row = csr_matrix(np.load(loc / f"accepted{k}.npy", mmap_mode="r"))
        assert np.array_equal(np.asarray(row.sum(axis=0)).ravel(), sums[k])
        raw.append(row)
    metrics = [measures(x, genes) for x in raw]
    eligible = [np.flatnonzero(m[:, 0] >= 500) for m in metrics]
    count = min(200, *[len(e) for e in eligible])
    bins, n, width = strata(metrics)
    print(
        count,
        "cells per donor at depth 500,",
        sum(n.values()),
        "in",
        len(n),
        "strata, width",
        width,
        flush=True,
    )
    print("input cells", sum(x.shape[0] for x in raw), flush=True)
    plan = pd.DataFrame(
        [
            {
                "donors": len(raw),
                "target": 500,
                "n": count,
                "matched_n": sum(n.values()),
                "strata": len(n),
                "scale": width,
                "draws": DRAWS,
            }
        ]
    )
    save("depth_design", plan, write)
    rng = np.random.default_rng(SEED)
    modes = ["sampled", "equal_depth", "matched", "same_size", "shared_bins"]
    unrestricted = np.random.default_rng(12508)
    restricted = np.random.default_rng(12509)
    pools = [np.concatenate([b[key] for key in n]) for b in bins]
    m = sum(n.values())
    output = {name: np.empty((DRAWS, len(raw), len(genes)), np.int32) for name in modes}
    quality = {name: np.empty((DRAWS, len(raw), len(QUALITY))) for name in modes}
    for i in range(DRAWS):
        for j, x in enumerate(raw):
            sample = x[rng.choice(eligible[j], count, replace=False)]
            depth = thin_counts(sample, rng, 500)
            take = np.concatenate(
                [rng.choice(bins[j][key], num, replace=False) for key, num in n.items()]
            )
            selected = x[take]
            same = x[unrestricted.choice(x.shape[0], m, replace=False)]
            shared = x[restricted.choice(pools[j], m, replace=False)]
            for key, matrix in zip(
                modes, [sample, depth, selected, same, shared], strict=True
            ):
                output[key][i, j] = np.asarray(matrix.sum(axis=0)).ravel()
                q = technical(matrix, genes)
                quality[key][i, j] = [q[k] for k in QUALITY]
        if (i + 1) % 10 == 0:
            print("complete", i + 1, flush=True)
    assert (output["equal_depth"].sum(axis=2) == count * 500).all()
    path = loc / "matched.npz"
    result = {
        **output,
        **{"quality_" + k: v for k, v in quality.items()},
        "full_quality": np.array(
            [[q[k] for k in QUALITY] for q in [technical(m, genes) for m in raw]]
        ),
        "genes": genes.values.astype(str),
        "index_sha256": np.array(
            hashlib.sha256((folder / "index.csv").read_bytes()).hexdigest()
        ),
    }
    if path.exists() and not write:
        with np.load(path) as z:
            for k, v in result.items():
                np.testing.assert_array_equal(v, z[k])
    else:
        np.savez_compressed(loc / "staged_match.npz", **result)
        (loc / "staged_match.npz").replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    generate(args.folder, args.write)
