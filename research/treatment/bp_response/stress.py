"""Evaluate fixed donor projections against depth-matched controls and weight permutations."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from compare import PRIMARY, load, references, unit
from counts import QUALITY
from headers import HERE, save
from pairwise import fixed, loo


def cpm(total):
    depth = total.sum(axis=-1, keepdims=True)
    assert (depth > 0).all()
    return np.log1p(1e6 * total / depth)


def evaluate(values, genes, vecs, reference, y):
    centered = values[:, ~reference, :] - values[:, reference, :].mean(
        axis=1, keepdims=True
    )
    scores = {}
    for key, v in vecs.items():
        idx = genes.get_indexer(v.index)
        assert (idx >= 0).all()
        s = unit(centered[:, :, idx]) @ unit(v.to_numpy())
        scores[key] = [fixed(x, y[None, :]).item() for x in s]
    return scores


def add_quality(scores, quality, y):
    for k, name in enumerate(QUALITY):
        scores[name] = [fixed(x[:, k], y[None, :]).item() for x in quality]
    scores["technical"] = [loo(x, y[None, :]).item() for x in quality]


def summarize(key, scores):
    for name, data in scores.items():
        v = np.asarray(data)
        yield {
            "profile": key,
            "reference": name,
            "draws": len(v),
            "mean": v.mean(),
            "median": np.median(v),
            "min": v.min(),
            "q025": np.quantile(v, 0.025),
            "q975": np.quantile(v, 0.975),
            "max": v.max(),
            "at_least_80pct": np.mean(v >= 0.8),
        }


def random_weights(table, vec, ref, y, draws=10000):
    x = table.loc[:, vec.index].to_numpy()
    z = unit(x[~ref] - x[ref].mean(axis=0))
    coeff = unit(vec.values)
    observed = fixed(z @ coeff, y[None, :]).item()
    rng = np.random.default_rng(12507)
    permuted = np.stack([rng.permutation(coeff) for _ in range(draws)])
    values = permuted @ z.T
    delta = values[:, y == 1, None] - values[:, None, y == 0]
    stats = np.where(np.abs(delta) < 1e-12, 0.5, delta > 0).mean(axis=(1, 2))
    assert np.isclose(stats[0], fixed(values[0], y[None, :])[0])
    return pd.DataFrame(
        [
            {
                "genes": len(coeff),
                "draws": draws,
                "observed": observed,
                "mean": stats.mean(),
                "q025": np.quantile(stats, 0.025),
                "median": np.median(stats),
                "q975": np.quantile(stats, 0.975),
                "as_good": int((stats >= observed - 1e-12).sum()),
                "fraction_as_good": np.mean(stats >= observed - 1e-12),
            }
        ]
    )


def main(where, platform, write):
    sets, ref, y, _ = load(where)
    base = sets["primary"]
    genes = base.columns
    vectors = references(genes, where.parent, platform)
    keep = {k: vectors[k] for k in PRIMARY + ["empirical", "separate"]}
    directions = pd.read_csv(
        HERE.parent / "current_v17" / "directions.csv", index_col="gene"
    )
    seeds = -directions.loc[keep["v17"].index].filter(regex="-(22|251)$")
    assert seeds.shape == (313, 6)
    np.testing.assert_array_equal(seeds.mean(axis=1), keep["v17"])
    keep.update({k: seeds[k] for k in seeds.columns})
    loc = where / "local"
    rows = []
    with np.load(loc / "sums.npz") as raw, np.load(loc / "matched.npz") as match:
        assert (
            match["index_sha256"].item()
            == raw["index_sha256"].item()
            == hashlib.sha256((where / "index.csv").read_bytes()).hexdigest()
        )
        np.testing.assert_array_equal(genes.to_numpy(), match["genes"])
        for key in [
            "primary",
            "strict",
            "sampled",
            "equal_depth",
            "matched",
            "same_size",
            "shared_bins",
        ]:
            if key in ("primary", "strict"):
                profile = cpm(raw[key][None, :, :])
            else:
                profile = cpm(match[key])
            if key == "primary":
                np.testing.assert_allclose(profile[0], base.values)
            scores = evaluate(profile, genes, keep, ref, y)
            if key != "strict":
                qc = (
                    match["full_quality"][None, :, :]
                    if key == "primary"
                    else match["quality_" + key]
                )
                add_quality(scores, qc[:, ~ref, :], y)
            rows.extend(summarize(key, scores))
    result = pd.DataFrame(rows)
    ref_scores = pd.read_csv(HERE / "decision.csv").set_index("reference").loc[PRIMARY]
    np.testing.assert_allclose(
        result[result.profile == "primary"].set_index("reference").loc[PRIMARY, "mean"],
        ref_scores.auc,
    )
    perm = random_weights(base, keep["v17"], ref, y)
    save("stability", result, write)
    save("permuted", perm, write)
    print(
        result.pivot(index="reference", columns="profile", values="mean")
        .round(3)
        .to_string()
    )
    print(perm.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("where", type=Path)
    p.add_argument("platform", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.where, args.platform, args.write)
