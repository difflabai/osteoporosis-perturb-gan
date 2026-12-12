"""Predict the four-hour response from other primary human osteoclast donors."""

from itertools import combinations, product

import numpy as np
import pandas as pd

RULES = ("zero", "mean", "shrink", "ridge")


def fit(c, d):
    # Rows are independent donors. Only training rows enter parameter estimates.
    n = len(c)
    m = d.mean(axis=0)
    x = c - c.mean(axis=0)
    scale = (x * x).sum() / n
    weight = np.divide(
        d.var(axis=0, ddof=1), n * m * m, out=np.ones_like(m), where=m != 0
    )
    sh = m * np.maximum(0, 1 - weight)
    if scale > 1e-12:
        w = np.linalg.solve(x @ x.T / scale + np.eye(n), d - m)

    def predict(untreated):
        base = np.repeat(m[None, :], len(untreated), axis=0)
        z = (untreated - c.mean(axis=0)) @ x.T / scale @ w if scale > 1e-12 else 0
        return np.stack(
            [np.zeros_like(base), base, np.broadcast_to(sh, base.shape), base + z]
        )

    return predict


def stats(c, d, train, test):
    pred = fit(c[train], d[train])(c[test])
    delta = d[test]
    sse = ((pred - delta) ** 2).sum(2)
    norm = np.linalg.norm(pred, axis=2) * np.linalg.norm(delta, axis=1)
    cos = np.divide(
        (pred * delta).sum(2), norm, out=np.zeros_like(norm), where=norm != 0
    )
    return sse.T, cos.T


def folds(n, groups):
    # These group IDs start at 1, including when day zero is missing.
    tests = [np.asarray(g) - 1 for g in groups]
    assert sorted(np.concatenate(tests)) == list(range(n))
    return [(np.setdiff1d(np.arange(n), test), test) for test in tests]


def validation(c, d, splits):
    sse = np.empty((len(d), len(RULES)))
    cos = np.empty_like(sse)
    for train, test in splits:
        sse[test], cos[test] = stats(c, d, train, test)
    return sse, cos


def report(c, t, groups):
    d = t - c
    splits = folds(len(d), groups)
    sse, cos = validation(c, d, splits)
    rows = []
    for group, idx in [("all", np.arange(len(d)))] + [
        ("fold" + str(f), v) for f, (_, v) in enumerate(splits)
    ]:
        for k, key in enumerate(RULES):
            rows.append(
                {
                    "test": group,
                    "method": key,
                    "held": len(idx),
                    "relative_sse": sse[idx, k].sum() / sse[idx, 0].sum(),
                    "lower_error_donors": (sse[idx, k] < sse[idx, 0]).sum(),
                    "mean_cosine": cos[idx, k].mean() if k else np.nan,
                }
            )
    signs = np.asarray(list(product([1, -1], repeat=len(d))))
    null = []
    # Complementary signs give different input profiles for ridge.
    for sign in signs:
        es, _ = validation(np.where(sign[:, None] > 0, c, t), sign[:, None] * d, splits)
        null.append(es.sum(0))
    null = np.array(null)
    assert np.allclose(null[0], sse.sum(0))
    assert np.allclose(null[:, 0], null[0, 0])
    for k in range(1, len(RULES)):
        rows[k]["flip_tail_over_zero"] = np.mean(null[:, k] <= null[0, k] + 1e-9)
    return pd.DataFrame(rows)


def curve(c, t, groups):
    d = t - c
    rows = []
    for f, (train, test) in enumerate(folds(len(d), groups)):
        for n in range(2, len(train) + 1):
            errors = []
            for sub in combinations(train, n):
                sse, cos = stats(c, d, np.asarray(sub), test)
                errors.append(np.stack([sse.sum(0) / sse[:, 0].sum(), cos.mean(0)]))
            metrics = np.mean(errors, 0)
            for k, key in enumerate(RULES):
                rows.append(
                    {
                        "test": "fold" + str(f),
                        "method": key,
                        "training_n": n,
                        "subsets": len(errors),
                        "held": len(test),
                        "relative_sse": metrics[0, k],
                        "mean_cosine": metrics[1, k] if k else np.nan,
                    }
                )
    return pd.DataFrame(rows)
