"""Extra precision checks after primary internal evaluation.

Use a common training set for each pair. Refit only the simple hip-line and
mean when resampling, excluding all replicates of each test molecule.
"""

from itertools import combinations

import numpy as np
import pandas as pd

from forecast import SEED, chemistry, predict, weights
from trials import cli, development, save


def ordering(frame, kernel=None, features=None):
    scores = []
    for left, right in combinations(sorted(frame.drug.unique()), 2):
        mask = frame.drug.isin([left, right])
        x = frame[mask]
        w = predict(frame[~mask], x, kernel, features)
        a = x[x.drug == left]
        b = x[x.drug == right]
        actual = np.sign(a.ratio.values[:, None] - b.ratio.values[None, :])
        if not actual.any():
            continue
        diff = w.loc[a.index].values[:, None, :] - w.loc[b.index].values[None, :, :]
        agree = 0.5 + 0.5 * actual[:, :, None] * np.sign(np.round(diff, 12))
        scores.append(pd.Series(agree[actual != 0].mean(axis=0), index=w.columns))
    t = pd.DataFrame(scores)
    return pd.DataFrame(
        {"model": t.columns, "drug_pairs": len(t), "pair_concordance": t.mean().values}
    )


def refit(t, counts):
    """Weighted normal equations in batches. Every sampled copy of the
    same molecule shares its test prediction and is absent from training."""
    group, names = pd.factorize(t.drug, sort=True)
    if counts.shape[1] != len(names):
        raise ValueError("Different resampling units")
    x = t.bmd.values
    y = np.log(t.ratio.values)
    w = weights(t)
    design = np.column_stack([np.ones(len(t)), x, y, x * x, x * y])
    bydrug = (np.eye(len(names))[group].T * w) @ design
    total = counts @ bydrug
    loss = np.zeros((len(counts), 2))
    valid = np.ones(len(counts), bool)
    for i in range(len(names)):
        m = group == i
        n, xx, yy, x2, xy = (total - counts[:, i, None] * bydrug[i]).T
        den = n * x2 - xx * xx
        valid &= (counts[:, i] == 0) | (den > 1e-8)
        slope = ((n * xy - xx * yy) / np.where(den > 1e-8, den, 1))[:, None]
        mean = (yy / np.maximum(n, 1))[:, None]
        pred = mean + slope * (x[m] - (xx / np.maximum(n, 1))[:, None])
        for h, p in enumerate([mean, pred]):
            loss[:, h] += np.abs(p - y[m]).mean(1) * counts[:, i]
    return (loss / counts.sum(1)[:, None])[valid]


def enumerate_samples(n):
    """All ways n draws can be divided among n drugs, with exact masses."""
    from math import factorial

    from scipy.special import factorial as factorial_array

    if n > 11:
        raise ValueError("Enumeration intended for the 11 molecules here")
    cuts = np.asarray(list(combinations(range(1, 2 * n), n - 1)), dtype=np.int16)
    counts = np.diff(cuts, axis=1, prepend=0, append=2 * n) - 1
    masses = (factorial(n) / float(n**n)) / factorial_array(counts).prod(axis=1)
    if not np.isclose(masses.sum(), 1) or not (counts.sum(axis=1) == n).all():
        raise ValueError("Check enumeration")
    use = (counts > 0).sum(axis=1) >= 3
    return counts[use], masses[use]


def exact(t, counts, mass):
    # Conditional on having at least two other drugs per test molecule.
    blocks = [refit(t, c) for c in np.array_split(counts, 16)]
    loss = np.vstack(blocks)
    if len(loss) != len(mass):
        raise ValueError("An enumerated fit is singular")
    delta = loss[:, 1] - loss[:, 0]
    order = np.argsort(delta)
    cdf = np.cumsum(mass[order]) / mass.sum()
    low, high = delta[order[np.searchsorted(cdf, [0.025, 0.975])]]
    return {
        "compositions": len(mass),
        "included_mass": mass.sum(),
        "lower": low,
        "upper": high,
        "improved_mass": mass[delta < 0].sum() / mass.sum(),
    }


def perturb(t):
    n = t.drug.nunique()
    original = refit(t, np.ones((1, n)))[0]
    samples = np.random.default_rng(SEED).multinomial(n, np.full(n, 1 / n), size=10000)
    distribution = refit(t, samples)
    diff = distribution[:, 1] - distribution[:, 0]
    return {
        "drugs": n,
        "resamples": len(distribution),
        "mean_mae": original[0],
        "hip_mae": original[1],
        "difference": original[1] - original[0],
        "low": np.quantile(diff, 0.025),
        "high": np.quantile(diff, 0.975),
        "improved": np.mean(diff < 0),
    }


def main():
    args = cli(__doc__)
    frame, _ = development(args.folder)
    k = chemistry()
    tables = []
    boot = []
    expanded = []
    counts, mass = enumerate_samples(11)
    for name, data in frame.groupby("endpoint"):
        x = data[data.drug.isin(k.index)]
        boot.append(dict(endpoint=name, **perturb(data)))
        expanded.append(dict(endpoint=name, **exact(data, counts, mass)))
        tables.append(ordering(data).assign(endpoint=name, panel="all"))
        tables.append(ordering(x, k).assign(endpoint=name, panel="organic"))
    save("common_training", pd.concat(tables, ignore_index=True), args.write)
    save("refit", pd.DataFrame(boot), args.write)
    save("enumerated", pd.DataFrame(expanded), args.write)


if __name__ == "__main__":
    main()
