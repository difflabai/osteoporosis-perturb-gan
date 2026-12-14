"""Exactly refit a leave-one-pair-out ridge rule under all allocations of treatment labels."""

import itertools

import numpy as np


def allocations(n, k):
    ids = np.array(list(itertools.combinations(range(n), k)))
    a = np.zeros((len(ids), n))
    a[np.arange(len(ids))[:, None], ids] = 1.0
    return a


def rank_matrix(score):
    delta = score[:, None] - score[None, :]
    return np.where(np.abs(delta) < 1e-12, 0.5, (delta > 0).astype(float))


def fixed(score, perms):
    """Accuracy over all positive-negative pairs for every candidate labeling."""
    assert np.isfinite(score).all()
    order = rank_matrix(score)
    return np.einsum("ki,ij,kj->k", perms, order, 1 - perms) / (
        perms.sum(1) * (1 - perms).sum(1)
    )


def pair_weights(x, train, i, j):
    """Return coefficients on the training labels for the difference between two predictions."""
    assert i != j and i not in train and j not in train
    a = x[train]
    sd = a.std(axis=0)
    ok = sd > 1.0e-10
    if not ok.any():
        return np.zeros(len(train))
    z = (a[:, ok] - a[:, ok].mean(axis=0)) / sd[ok]
    gram = z @ z.T / z.shape[1]
    delta = (x[i, ok] - x[j, ok]) / sd[ok]
    h = delta @ z.T / z.shape[1]
    w = np.linalg.solve(gram + np.eye(len(z)), h)
    return w - w.mean()


def loo(x, perms):
    n = x.shape[0]
    total = np.zeros(len(perms))
    pair_n = np.zeros(len(perms), dtype=int)
    for i, j in itertools.combinations(range(n), 2):
        use = perms[:, i] != perms[:, j]
        ids = np.array([k for k in range(n) if k not in (i, j)])
        weight = pair_weights(x, ids, i, j)
        delta = (perms[use][:, ids] @ weight) * (perms[use, i] - perms[use, j])
        total[use] += np.where(np.abs(delta) < 1e-12, 0.5, delta > 0)
        pair_n[use] += 1
    np.testing.assert_equal(pair_n, perms.sum(1) * (1 - perms).sum(1))
    return total / pair_n


def curve(x, y, fraction, seed=12505, repeats=20):
    estimates = []
    case, other = [np.flatnonzero(y == k) for k in (1, 0)]
    rng = np.random.default_rng(seed)
    for _ in range(repeats):
        correct = []
        for i, j in itertools.product(case, other):
            train = np.concatenate(
                [
                    rng.permutation(g[g != k])[: max(1, round((len(g) - 1) * fraction))]
                    for g, k in [(case, i), (other, j)]
                ]
            )
            d = pair_weights(x, train, i, j) @ y[train]
            correct.append(0.5 if abs(d) < 1e-12 else float(d > 0))
        estimates.append(np.mean(correct))
    return np.array(estimates)


def holm(p):
    p = np.asarray(p)
    idx = np.argsort(p)
    out = np.zeros_like(p, dtype=float)
    out[idx] = np.minimum(1, np.maximum.accumulate(p[idx] * np.arange(len(p), 0, -1)))
    return out
