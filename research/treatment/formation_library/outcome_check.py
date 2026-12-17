"""Test published shortlist membership. No imputed clinical or activity labels."""

import argparse
import json
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from library import HERE, ROOT, ROUND, emit, read, stamp
from paper import verify

sys.path.insert(0, str(ROOT / "wider_tests"))
import evaluate as compare
from inputs import COMPS, PRIME

from rna import PANEL

SEED = 18122026


def reported():
    x = verify(read("reported.csv"))
    z = read("verified.csv")
    r = x.merge(z, on="location", how="left", validate="1:1")
    c = read("coverage.csv").set_index("key")
    if (
        len(r) != 11
        or r.status.isna().any()
        or r.loc[r.key.ne(""), "key"].duplicated().any()
    ):
        raise ValueError("Unknown membership")
    for k in ["near", "exact"]:
        r["rna_" + k] = r.key.map(c[k])
    return r


def sample(initial=False):
    x = read("compounds.csv")
    grouping = read("training.csv").set_index("key")
    if not x.key.isin(grouping.index).all():
        raise ValueError("Family mismatch")
    x["old_family"] = x.key.map(grouping.old_family)
    x["family"] = x.key.map(grouping.family)
    p = reported()
    if initial:
        x = x[x.first_pass].copy()
        col = "dictionary"
        # The first dictionary gave separate and sometimes conflicting codes.
        labels = read("first.csv").set_index("key")
        x["name"] = x.key.map(labels.name)
        x["code"] = x.key.map(labels.code)
    else:
        x = x[x.primary].copy()
        col = "key"
    h = set(p.loc[p[col] != "", col])
    if not h.issubset(x.key) or not x.key.is_unique:
        raise ValueError("Unassignable positive")
    for row in p.itertuples():
        k = getattr(row, col)
        if k and row.location not in x.set_index("key").loc[k, "code"].split("|"):
            raise ValueError("Wrong rack")
    x["reported"] = x.key.isin(h)
    x["category"] = x.key.map(p[p[col].ne("")].set_index(col).category)
    x["slot"] = x.reported.astype(int)
    x["target"] = x.slot
    x["outcome"] = x.reported.map({True: "pass", False: "fail"})
    x["flag"] = False
    e = read("../parent_levels/current.csv").set_index("key")
    for k in ["free_peak_min_uM", "free_peak_max_uM", "result", "gap"]:
        x[k] = x.external_id.map(e[k]).where(x.verified & (not initial))
    lo = pd.to_numeric(x.free_peak_min_uM, errors="coerce")
    hi = pd.to_numeric(x.free_peak_max_uM, errors="coerce")
    x["comparison"] = np.select(
        [~x.verified | initial, lo.ge(10), hi.ge(10), hi.gt(0)],
        [
            "unverified or outside",
            "within lower estimate",
            "upper only",
            "above estimates",
        ],
        default="unknown",
    )
    x["credible"] = x.comparison.eq("within lower estimate")
    return x.drop(columns=["smiles", "test", "um"])


def assess(x):
    if x[["slot", "family", "id"]].isna().any().any() or not x.id.is_unique:
        raise ValueError("Primary coverage")
    if not x["rank"].is_unique or len(x) < 10:
        raise ValueError("Incomplete ranking")


def outcomes(check=False):
    meta = json.loads((HERE / "frozen.json").read_text())
    if (
        any(stamp(HERE / k) != v for k, v in meta["inputs"].items())
        or stamp(ROUND / "picks.json") != meta["picks"]
    ):
        raise ValueError("Changed freeze")
    z = read("predictions.csv.gz")
    r = reported()
    emit("locations.csv", r, check)
    reference = sample()
    first = sample(True)
    labels = reference.drop(columns=["slot", "target", "flag", "outcome"])
    emit("outcomes.csv", labels, check)
    summary = []
    main = None
    ranks = None
    for name, w in z.groupby("pool", sort=True):
        s = first if name == "initial" else reference
        y = w.drop(columns="previous").merge(
            s.drop(columns=["name", "family"]), on="key", how="left", validate="m:1"
        )
        for _, a in y.groupby("rule"):
            assess(a)
        t, b = compare.summary(y, name, 1)
        t = t.drop(
            columns=[
                "fraction",
                "flags",
                "flags10",
                "flags_total",
                "spearman",
                "unknown_total",
                "unknown10",
                "unknown",
                "max_hits",
            ]
        )
        t["chance5"] = hypergeom.sf(t.hits - 1, t.n, t.hits_total, 5)
        t["chance10"] = hypergeom.sf(t.hits10 - 1, t.n, t.hits_total, 10)
        t["expected5"] = 5 * t.hits_total / t.n
        t["credible_hits"] = [
            int((b[k].head(5).reported & b[k].head(5).credible).sum()) for k in t.rule
        ]
        t["strong5"] = [int(b[k].head(5).category.eq("strong").sum()) for k in t.rule]
        summary.append(t)
        if name == "near":
            main = y
            ranks = b
    if main is None or main.key.nunique() != 550:
        raise ValueError("Changed panel")
    vals = {k: t.id.head(5).to_list() for k, t in ranks.items()}
    if vals != json.loads((ROUND / "picks.json").read_text()):
        raise ValueError("Unregistered picks")
    with patch.multiple(compare, SEED=SEED, MAIN=PANEL):
        diff = compare.paired(ranks, main, draws=10000)
    result = pd.concat(summary, ignore_index=True)
    score = result[result.pool == "near"].set_index("rule")
    for a in diff:
        a["change"] = score.at[PRIME, "ap"] - score.at[a["reference"], "ap"]
    pairs = pd.DataFrame(diff)
    hit = score.loc[PRIME]
    gate = {
        "covered": bool(hit.hits_total >= 5),
        "families": bool(hit.hit_families >= 2),
        "more_hits": bool((hit.hits > score.loc[COMPS, "hits"]).all()),
        "positive_intervals": bool(
            (pairs[pairs.reference.isin(COMPS)].low > 0).sum() == 3
        ),
        "within_estimates": bool(hit.credible_hits >= 1),
    }
    decision = {"rule": PRIME, "criteria": gate, "advance": all(gate.values())}
    cols = [
        "key",
        "name",
        "family",
        "rule",
        "rank",
        "score",
        "code",
        "reported",
        "category",
        "listed",
        "verified",
        "comparison",
        "previous",
        "old_family",
        "training_parent",
        "id",
    ]
    emit("slots.csv", main.loc[main["rank"] <= 10, cols], check)
    emit("retrieved.csv", main.loc[main.reported, cols], check)
    emit("overlap.csv", compare.overlap(main), check)
    emit("intervals.csv", pairs, check)
    emit("results.csv", result, check)
    emit("decision.json", decision, check)
    emit(
        ROUND / "outcomes.csv", ranks[PRIME][["id", "outcome"]].sort_values("id"), check
    )
    print(score[["n", "hits_total", "hits", "hits10", "ap"]].round(4).to_string())
    print(decision)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    outcomes(p.parse_args().check)
