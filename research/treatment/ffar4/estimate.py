"""Compare the frozen maturation predictors to the day-nine human bone readout."""

import argparse
import itertools as it
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from freeze import (
    ALL,
    CORE,
    HERE,
    coefficient,
    data,
    fixed,
    groups,
    linear_map,
    receipt,
    record,
    source,
)


def holm(values):
    a = np.asarray(values)
    order = np.argsort(a)
    results = np.empty_like(a, dtype=float)
    results[order] = np.minimum(
        1, np.maximum.accumulate(a[order] * np.arange(len(a), 0, -1))
    )
    return results


def uncalibrated(z, y, perms):
    pairs = [p for _, _, te in groups() for p in it.combinations(te, 2)]
    assert len(pairs) == 7
    rows = []
    for method in (*CORE, "TRAP"):
        pred = fixed(z, method) if method != "TRAP" else z["fold0"][method]
        signs = [np.sign((pred[i] - pred[j]) * (y[i] - y[j])) for i, j in pairs]
        rank = spearmanr(pred, y).statistic
        plan = np.argsort(-pred, kind="stable")[:3]
        top3 = np.argsort(-y, kind="stable")[:3]
        assert len(np.unique(pred)) == 8 and len(np.unique(y)) == 8
        centered = np.argsort(np.argsort(pred)) - 3.5
        rho = (
            (np.argsort(np.argsort(perms, axis=1), axis=1) - 3.5)
            @ centered
            / (centered @ centered)
        )
        np.testing.assert_allclose(rank, rho[0], atol=1e-12)
        rows.append(
            {
                "predictor": method,
                "spearman": rank,
                "p_positive": (rho >= rank - 1e-11).mean(),
                "within_correct": signs.count(1),
                "within_ties": signs.count(0),
                "within_pairs": len(pairs),
                "top3": len(set(top3) & set(plan)),
            }
        )
    out = pd.DataFrame(rows)
    return out.assign(holm=holm(out.p_positive))


def mse(ys, op, ix):
    return np.square((ys @ op.T - ys)[..., ix]).mean(axis=-1)


def supervised(z, y, perm):
    main = []
    all_omit = []
    methods = ("mean", *ALL, "TRAP")
    idx = np.arange(8)
    for drop in [None, *idx]:
        use = idx if drop is None else idx[idx != drop]
        op_mean = linear_map(z, "mean", drop)
        base = mse(y, op_mean, use)
        if drop is None:
            base_shuffle = mse(perm, op_mean, use)
        for method in methods:
            op = linear_map(z, method, drop)
            pred = op @ y
            error = mse(y, op, use)
            gain = 1 - error / base
            if drop is not None:
                all_omit.append(
                    {
                        "predictor": method,
                        "gain": gain,
                        "mae": np.abs(pred[use] - y[use]).mean(),
                    }
                )
                continue
            shuffled = base_shuffle - mse(perm, op, use)
            np.testing.assert_allclose(shuffled[0], base - error, atol=1e-9)
            main.append(
                {
                    "predictor": method,
                    "mse": error,
                    "gain": gain,
                    "rmse": np.sqrt(error),
                    "mae": np.abs(pred - y).mean(),
                    "rank": spearmanr(pred, y).statistic,
                    "p_gain": np.mean(shuffled >= base - error - 1e-11)
                    if method != "mean"
                    else np.nan,
                }
            )
    results = pd.DataFrame(main).set_index("predictor")
    results["holm"] = np.r_[np.nan, holm(results.p_gain.iloc[1:])]
    omission = (
        pd.DataFrame(all_omit)
        .groupby("predictor")
        .gain.agg(["min", "max", lambda x: x.gt(0).sum()])
    )
    omission.columns = ["omit_min_gain", "omit_max_gain", "omit_better"]
    return results.join(omission).reset_index()


def learn(z, y):
    results = []
    for method in ("mean", *ALL, "TRAP"):
        for k in range(2, 7):
            err = []
            n = 0
            for label, tr, te in groups():
                if k > len(tr):
                    continue
                e = []
                for inds in it.combinations(tr, k):
                    subset = np.array(inds)
                    weights = (
                        coefficient(z[label][method], subset, te)
                        if method != "mean"
                        else np.ones((len(te), k)) / k
                    )
                    e.append((weights @ y[subset] - y[te]) ** 2)
                    n += 1
                err.extend(np.mean(e, axis=0))
            results.append(
                {
                    "predictor": method,
                    "labels": k,
                    "held": len(err),
                    "fits": n,
                    "rmse": np.sqrt(np.mean(err)),
                }
            )
    return pd.DataFrame(results)


def gradient(x, y):
    a = x - x.mean(0)
    k = a @ a.T
    scale = np.diag(k).mean()
    assert scale > 0
    return a.T @ np.linalg.solve(k + np.eye(len(x)) * scale, y - y.mean())


def drug_transfer(x, y):
    bis = HERE.parent / "bisphosphonate"
    drugs = pd.read_csv(bis / "predicted.csv.gz", index_col="gene")
    prior = pd.read_csv(bis / "projections.csv").set_index("name")
    assert list(drugs.columns) == list(prior.index)
    ix = x.columns.intersection(drugs.index)
    effects = drugs.loc[ix].values.T
    effects = effects / np.linalg.norm(effects, axis=1, keepdims=True)
    out = prior[["class_member", "empirical", "v17"]].copy()
    # Reuse the exact day-nine ridge rule on all genes, and restrict only for the cosine.
    cols = []
    for label, tr, _ in groups():
        w = pd.Series(gradient(x.values[tr], y[tr]), index=x.columns).loc[ix].values
        out[label] = -(effects @ w) / np.linalg.norm(w)
        cols.append(label)
    out["functional_mean"] = out[cols].mean(axis=1)
    for name in ["empirical", "v17", "functional_mean", *cols]:
        out[name + "_rank"] = out[name].rank(ascending=False, method="average")
    out["shared_genes"] = len(ix)
    return out.sort_values("functional_mean_rank").reset_index()


def analyze(folder, bone, write):
    x, z = data(folder, bone)
    record("forecast", receipt(z), False)
    activity = source(folder, "OC_activity.txt").set_index("Donor")
    assert sorted(activity.index) == ["Donor" + str(n) for n in x.index]
    a = activity.loc[["Donor" + str(n) for n in x.index]]
    y = a.Resorption.to_numpy(float)
    assert np.isfinite(y).all() and (y > 0).all()
    for ref in z.values():
        ref["TRAP"] = a.TRAP_d9.to_numpy(float)
    perm = np.asarray(list(it.permutations(y)))
    assert perm.shape == (40320, 8)
    ranks = uncalibrated(z, y, perm)
    results = supervised(z, y, perm)
    curves = learn(z, y)
    responses = drug_transfer(x, y)
    for name, frame in [
        ("uncalibrated", ranks),
        ("prediction", results),
        ("curves", curves),
        ("transfer", responses),
    ]:
        record(name, frame, write)
    print(ranks.round(4).to_string(index=False))
    print(results.round(4).to_string(index=False))
    print(curves.pivot(index="predictor", columns="labels", values="rmse").round(3))
    for key in responses.filter(regex="_rank$"):
        picks = responses.nsmallest(5, key)
        print(key, picks.class_member.sum(), picks.name.tolist())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("bone", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    analyze(args.folder, args.bone, args.write)
