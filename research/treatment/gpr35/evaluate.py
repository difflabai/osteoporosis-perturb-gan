"""Assess frozen shortlists, censoring, similarity and whole-cluster uncertainty."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom, spearmanr

from rank import RULES, SIZES, save
from records import HERE, outcomes


def measured(raw, split):
    result = []
    for key, sub in raw.groupby("key"):
        valid = (
            (sub.standard_relation.isin(["=", ">"]) & sub.value.gt(0))
            if split == "dose"
            else (sub.standard_relation.eq("=") & sub.value.notna())
        )
        if not valid.all():
            status = "unknown"
            val = np.nan
            effect = np.nan
            exact = False
        else:
            exact = bool(sub.standard_relation.eq("=").all())
            if split == "dose":
                # The median of lower limits bounds the true median from below.
                lower = np.log10(sub.value.to_numpy())
                upper = np.where(sub.standard_relation.eq("="), lower, np.inf)
                val = 10.0 ** np.median(lower)
                status = (
                    "hit"
                    if np.median(upper) <= 3
                    else "miss"
                    if np.median(lower) > 3
                    else "unknown"
                )
                effect = 9 - np.median(lower) if exact else np.nan
            else:
                val = float(sub.value.median())
                status = "hit" if val >= 50 else "miss"
                effect = val
        result.append(
            {
                "key": key,
                "records": len(sub),
                "median_or_bound": val,
                "exact": exact,
                "endpoint": status,
                "effect_for_rank": effect,
            }
        )
    return pd.DataFrame(result)


def uncertainty(group, first, second, boot=10000):
    a, b = (group[group.rule.eq(k) & group.selected] for k in (first, second))
    # Pairs are preserved through shared parent IDs and shared 0.60-similarity clusters.
    # Fixed list contributions, no retraining or redrawing best-ranked molecules.
    union = pd.concat([a, b], ignore_index=True)
    counts = (
        union.groupby(["cluster", "rule"]).size().unstack(fill_value=0)[[first, second]]
    )
    hits = (
        union.endpoint.eq("hit")
        .groupby([union.cluster, union.rule])
        .sum()
        .unstack(fill_value=0)[[first, second]]
    )
    groups = counts.gt(0).sum()
    n = len(counts)
    rng = np.random.default_rng(1206)
    draw = rng.multinomial(n, np.repeat(1 / n, n), size=boot)
    den = draw @ counts.to_numpy()
    ok = den.min(axis=1) > 0
    # Rescale yields to the same budget, even when cluster sizes differ.
    rates = (draw[ok] @ hits.to_numpy()) / den[ok]
    delta = len(a) * (rates[:, 0] - rates[:, 1])
    estimable = int(groups.min()) > 1 and np.ptp(delta) > 0
    return {
        "first": first,
        "second": second,
        "overlap": len(set(a.key) & set(b.key)),
        "clusters": n,
        "clusters_first": groups.iloc[0],
        "clusters_second": groups.iloc[1],
        "extra_hits": hits[first].sum() - hits[second].sum(),
        "resamples_including_both": int(ok.sum()),
        "lower": np.percentile(delta, 2.5) if estimable else np.nan,
        "upper": np.percentile(delta, 97.5) if estimable else np.nan,
    }


def summarize(group):
    rows = []
    for name, part in group.groupby("rule"):
        top = part[part.selected]
        positive = part.endpoint.eq("hit")
        hits = top.endpoint.eq("hit").sum()
        missing = top.endpoint.eq("unknown").sum()
        available = part.effect_for_rank.notna()
        # Negative ordinal rank incorporates each declared tie breaker.
        rho = spearmanr(
            -part.loc[available, "rank"], part.loc[available, "effect_for_rank"]
        ).statistic
        rows.append(
            {
                "rule": name,
                "n": len(part),
                "positive": positive.sum(),
                "k": len(top),
                "confirmed": hits,
                "unresolved": missing,
                "upper_yield": hits + missing,
                "random_expected": len(top) * positive.mean(),
                "random_at_least": hypergeom.sf(
                    hits - 1, len(part), int(positive.sum()), len(top)
                ),
                "rank_exact_n": available.sum(),
                "rank_spearman": rho,
            }
        )
    return rows


def tables(path):
    registry = pd.read_csv(HERE / "registry.csv")
    rankings = pd.read_csv(HERE / "ranking.csv")
    all_rows = []
    performance = []
    compare = []
    details = []
    for split in ("dose", "library"):
        raw = outcomes(path, registry, split)
        summary = measured(raw, split)
        details.append(
            raw[["activity_id", "split", "key", "standard_relation", "value"]]
        )
        x = rankings[rankings.split.eq(split)].merge(
            summary, on="key", validate="many_to_one", how="left"
        )
        assert x.endpoint.notna().all()
        for far, group in x.groupby("far"):
            assert not group.duplicated(["rule", "key"]).any()
            assert group.groupby("key").rule.nunique().eq(len(RULES)).all()
            assert group[group.selected].groupby("rule").size().eq(SIZES[split]).all()
            assert group.groupby("key").cluster.nunique().eq(1).all()
            for entry in summarize(group):
                performance.append({"split": split, "far": far, **entry})
            for first, second in combinations(("ridge", "neighbor", "acids"), 2):
                compare.append(
                    {"split": split, "far": far, **uncertainty(group, first, second)}
                )
        all_rows.append(x)
    table = pd.concat(all_rows, ignore_index=True)
    checked = table[~table.far & table.rule.eq("ridge")].copy()
    common = checked[checked.duplicated("key", keep=False)].sort_values(
        ["key", "split"]
    )
    return {
        "held_records": pd.concat(details, ignore_index=True),
        "results": table[table.selected].reset_index(drop=True),
        "performance": pd.DataFrame(performance),
        "differences": pd.DataFrame(compare),
        "shared": common.reset_index(drop=True),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    data = tables(args.file)
    print(data["performance"].round(3).to_string(index=False))
    save(data, args.write)
