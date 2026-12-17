"""Challenge an exploratory formation warning in existing data. No model fitting."""

import argparse
import itertools
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom, spearmanr

from fit import training
from inputs import SEED
from recover import catalogue, mean_lines, unit
from roster import HERE, D, emit, read

PANEL = ["ACP5", "CTSK", "MMP9", "TNFRSF11A"]
R = 10000


def rank(score):
    return (
        np.argsort(np.argsort(-score, axis=-1, kind="stable"), axis=-1, kind="stable")
        + 1
    )


def metric(score, label):
    order = np.argsort(-score, axis=-1, kind="stable")
    y = label[order]
    return (y * y.cumsum(axis=-1) / np.arange(1, len(label) + 1)).sum(axis=-1) / max(
        1, label.sum()
    )


def assess(score, t):
    known = t.slot.notna().to_numpy()
    label = t.slot.fillna(0).to_numpy()
    k = int(label[rank(score) <= 5].sum())
    z = t[known]
    return {
        "n": len(t),
        "observed": len(z),
        "warnings": int(label.sum()),
        "hits": k,
        "unknown": int((~known & (rank(score) <= 5)).sum()),
        "ap": metric(score[known], label[known]),
        "rho": spearmanr(score[known], -z.alp).statistic,
        "chance": float(hypergeom.sf(k - 1, len(t), int(label.sum()), 5)),
    }


def input_data(folder):
    z = read(HERE / "selected.csv.gz")
    g = np.load(folder / "genes.npy")
    x = np.load(folder / "values.npy", mmap_mode="r")
    index = pd.Index(np.load(folder / "rows.npy"))
    a = read(HERE / "signals.csv").query("pool=='near'").set_index("key")
    src = read(folder / "meta.csv")
    t = z[z.distance.le(1)].copy()
    pd.testing.assert_series_equal(
        src.set_index("row").loc[t.row, "sig_id"].reset_index(drop=True),
        t.sig_id.reset_index(drop=True),
    )
    p = read(HERE / "compounds.csv", dtype={"code": str})
    tr = training(p)
    extra = read(HERE / "outcomes.csv", na_values=[""]).set_index("key")
    p["alp"] = p.key.map(extra.alp)
    p["slot"] = p.key.map(extra.slot)
    p.loc[~p.test, "alp"] = tr[~p.test.to_numpy(), 0]
    p.loc[~p.test, "slot"] = (p.loc[~p.test, "alp"] <= 0.7).astype(float)
    p = p[p.key.isin(a.index)].reset_index(drop=True)
    if not p.key.is_monotonic_increasing:
        raise ValueError("Unexpected order")
    axes = []
    lines = {}
    for key, group in t.groupby("key", sort=True):
        code, labels = pd.factorize(group.cell_iname, sort=True)
        val = unit(x[index.get_indexer(group.row)])
        center = np.zeros((len(labels), len(g)))
        np.add.at(center, code, val)
        center /= np.bincount(code)[:, None]
        np.testing.assert_allclose(center.mean(0), mean_lines(val, code), atol=1e-13)
        axes.append(unit(center.mean(0)))
        lines[key] = (labels.tolist(), center)
    if list(lines) != list(p.key):
        raise ValueError("Wrong order")
    basis = np.stack(axes)
    loc = pd.Index(g).get_indexer(PANEL)
    if loc.min() < 0:
        raise ValueError("Missing inferred genes")
    np.testing.assert_allclose(
        -basis[:, loc].mean(1), a.loc[p.key, "breakdown_best"], atol=1e-12
    )
    return p, basis, pd.Index(g), lines


def pairs(t):
    z = read(HERE / "predictions.csv.gz").query(
        "fraction==1 and pool=='near' and rank<=5"
    )
    options = z.groupby("rule").key.apply(set)
    if len(options) != 19 or any(len(v) != 5 for v in options):
        raise ValueError("Missing lists")
    v = t[t.slot.notna()]
    count = v.family.value_counts()
    groups = v.set_index("key").family
    results = []
    for left, right in itertools.combinations(v.key, 2):
        a, b = groups[left], groups[right]
        pair = {left, right}
        results.append(
            {
                "distinct": a != b,
                "weight": 1 / (count[a] * count[b]),
                "fixed": pair.issubset(options["breakdown_best"]),
                "any_list": any(pair.issubset(y) for y in options),
            }
        )
    stats = pd.DataFrame(results)
    out = []
    for name, sub, w in [
        ("all pairs", stats, False),
        ("different families", stats[stats.distinct], False),
        ("equal family pairs", stats[stats.distinct], True),
    ]:
        for rule in ["fixed", "any_list"]:
            out.append(
                {
                    "comparison": name,
                    "list": rule,
                    "pairs": len(sub),
                    "both": int(sub[rule].sum()),
                    "fraction": np.average(
                        sub[rule], weights=sub.weight if w else None
                    ),
                }
            )
    return pd.DataFrame(out)


def panels(t, matrix, genes):
    label = t.slot.fillna(0).to_numpy()
    mask = t.slot.notna().to_numpy()
    reg = catalogue.read("geneinfo_beta.txt")
    common = genes.isin(reg[reg.feature_space == "best inferred"].gene_symbol)
    idx = genes.get_indexer(PANEL)
    if not np.all(common[idx]):
        raise ValueError("Not best inferred")
    score = -matrix[:, idx].mean(1)
    ap = metric(score[mask], label[mask])
    ref = np.where(common & ~genes.isin(PANEL))[0]
    stats = np.column_stack([matrix.mean(0), matrix.std(0)])
    scaled = (stats - stats[common].mean(0)) / stats[common].std(0)
    pool = [
        ref[
            np.argsort(np.linalg.norm(scaled[ref] - scaled[j], axis=1), kind="stable")[
                :100
            ]
        ]
        for j in idx
    ]
    rng = np.random.default_rng(SEED)
    results = []
    for method in ["uniform", "matched"]:
        sample = []
        while len(sample) < R:
            choice = (
                rng.choice(ref, 4, replace=False)
                if method == "uniform"
                else [rng.choice(x) for x in pool]
            )
            if len(set(choice)) == 4:
                sample.append(choice)
        mat = -matrix[:, np.array(sample)].mean(2).T
        count = (rank(mat) <= 5) @ label
        precision = metric(mat[:, mask], label[mask])
        results.append(
            {
                "method": method,
                "panels": len(sample),
                "genes": len(ref),
                "both": int((count == 2).sum()),
                "at_least_ap": int((precision >= ap - 1e-13).sum()),
                "ap": ap,
            }
        )
    return pd.DataFrame(results), score + matrix[:, common].mean(1)


def checks(folder, check=False):
    if D != "osteo":
        raise ValueError(D)
    p, basis, genes, lines = input_data(folder)
    idx = genes.get_indexer(PANEL)
    score = -basis[:, idx].mean(1)
    t = p[p.test].copy()
    e = p[~p.test].copy()
    t["score"] = score[t.index]
    e["score"] = score[e.index]
    t["rank"] = rank(t.score.to_numpy())
    e["rank"] = rank(e.score.to_numpy())
    if len(t) != 37 or len(e) != 52 or t.slot.sum() != 2:
        raise ValueError("Incorrect panel")
    e["other_family"] = ~e.family.isin(t.family)
    emit("warning_pairs.csv", pairs(t), check)
    rand, adj = panels(t, basis[t.index], genes)
    emit("warning_genes.csv", rand, check)
    records = []
    for level, g in [
        ("original", t),
        ("other study", e),
        ("other families", e[e.other_family]),
    ]:
        records.append(dict(check=level, **assess(g.score.to_numpy(), g)))
    for j, key in enumerate(PANEL):
        v = -basis[t.index][:, np.delete(idx, j)].mean(1)
        records.append(dict(check="without " + key, **assess(v, t)))
        t["rank_without_" + key] = rank(v)
    records.append(dict(check="centered", **assess(adj, t)))
    detail = []
    for omit in sorted({s for k in t.key for s in lines[k][0]}):
        z = []
        for k in t.key:
            names, center = lines[k]
            keep = center[np.array(names) != omit]
            z.append(-unit(keep.mean(0))[idx].mean() if len(keep) > 0 else np.nan)
        ok = np.isfinite(z)
        detail.append(
            dict(
                removed=omit,
                affected=sum(omit in lines[k][0] for k in t.key),
                **assess(np.array(z)[ok], t[ok]),
            )
        )
    emit("warning_lines.csv", pd.DataFrame(detail), check)
    emit("warning_tests.csv", pd.DataFrame(records), check)
    fields = ["key", "name", "family", "source", "alp", "slot", "score", "rank"]
    emit(
        "warning_ranks.csv",
        pd.concat(
            [
                t[fields + [a for a in t if a.startswith("rank_without")]],
                e[fields + ["other_family"]],
            ],
            ignore_index=True,
        ).sort_values(["source", "rank"]),
        check,
    )
    print(
        pd.DataFrame(records)[["check", "n", "warnings", "hits", "rho", "ap"]].round(3)
    )
    print(rand.to_dict("records"))
    print(pd.DataFrame(detail).groupby(["n", "hits"]).size())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--folder", required=True, type=Path)
    p.add_argument("--check", action="store_true")
    checks(**vars(p.parse_args()))
