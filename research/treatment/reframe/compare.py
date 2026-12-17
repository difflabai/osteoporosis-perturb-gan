"""Count one drug once, keeping exposure, growth, other signals and missing results separate."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from common import HERE, OLD, ROOT, read, save
from shortlist import verify


def roster():
    f = read(ROOT / "growth_transfer/families.csv")
    f = f[f.role.isin(["listed", "no features"])][
        ["key", "name", "inchikey", "role", "family"]
    ]
    a = read(ROOT / "extended/enrolled.csv")
    c = read(ROOT / "parent_levels/current.csv")
    if set(c.key) != set(a[a.group.isin(["original", "added"])].key):
        raise ValueError("New panel")
    g = read(ROOT / "growth_transfer/blood.csv")[
        ["key", "free_peak_min_uM", "free_peak_max_uM", "reference"]
    ]
    # The bone report has its own exposure decisions. Use the cross-project table only elsewhere.
    c = c.merge(a[["key", "group"]], on="key", validate="1:1")
    b = pd.concat(
        [
            c[
                [
                    "key",
                    "group",
                    "result",
                    "gap",
                    "reason",
                    "reference",
                    "free_peak_min_uM",
                    "free_peak_max_uM",
                ]
            ],
            g[~g.key.isin(c.key)].assign(group="outside"),
        ],
        ignore_index=True,
    )
    x = f.merge(b, on="key", validate="1:1")
    if len(x) != 593:
        raise ValueError("Dropped registry entry")
    return x


def combine():
    x = roster()
    t = read(HERE / "listed.csv")
    cols = ["key", "name", "group", "role", "family"]
    q = x.merge(t.drop(columns=["fold"]), how="left", on=cols, validate="1:1")
    if len(t) != q.ids.count():
        raise ValueError("Lost source IDs")
    h = read(ROOT / "repurpose/assays.csv").query("role=='listed'")[
        ["key", "target", "target_call", "growth_10"]
    ]
    u = read(ROOT / "specificity/drugs.csv")[["key", "hit", "previous_repeat"]].rename(
        columns={"hit": "pattern_match"}
    )
    m = (
        read(HERE / "missing_listed.csv")
        .sort_values(["key", "genes", "CID"], ascending=[True, False, True])
        .drop_duplicates("key")
    )
    p = (
        read(ROOT / "growth_transfer/prism_features.csv.gz")
        .query("prism_level==10")[["key", "median", "n"]]
        .rename(columns={"median": "prism_pct", "n": "prism_lines"})
    )
    q = q.merge(h, on="key", how="left", validate="1:1").merge(
        u, on="key", how="left", validate="1:1"
    )
    q = q.merge(p, on="key", how="left", validate="1:1").merge(
        m[["key", "meets", "estimate", "partial", "precision", "sensitivity"]],
        on="key",
        how="left",
        validate="1:1",
    )
    q["coverage"] = np.select(
        [q.ids.isna(), q.hit.isna()],
        ["No structure match", "Too few genes"],
        default="Scored",
    )
    q["gene_call"] = np.select(
        [q.hit.eq(1), q.hit.eq(0)], ["Match", "Miss"], default="Unknown"
    )
    q["growth"] = np.select(
        [q.prism_pct.lt(80), q.prism_pct.ge(80)],
        ["warning", "clear"],
        default="unknown",
    )
    have = q.target.notna() & q.prism_pct.notna()
    if (q.growth_10[have] != q.growth[have]).any():
        raise ValueError("Earlier growth conflict")
    q.loc[q.growth_10.notna(), "growth"] = q.growth_10.dropna()
    q["blood"] = np.select(
        [
            q.free_peak_min_uM.ge(10),
            q.free_peak_max_uM.ge(10),
            q.free_peak_max_uM.lt(10),
        ],
        ["Within lower estimate", "Upper estimate only", "Above estimate"],
        default="Unknown",
    )
    q["repeat"] = np.where(
        q.target.notna() & q.hit.notna(), (q.target > OLD) & q.hit.eq(1), np.nan
    )
    return q.sort_values("key").reset_index(drop=True)


def levels(q):
    h = read(ROOT / "extended/signals.csv.gz")
    v = read(ROOT / "extended/concentrations.csv.gz")
    x = v[["key", "pert_dose", "records", "score", "growth", "panel"]].merge(
        h, on=["key", "pert_dose"], validate="1:1"
    )
    if not np.allclose(x.score, x.direct, equal_nan=True):
        raise ValueError("Changed old direction")
    x = x[x.pert_dose.le(5) & x.key.isin(q[q.group.ne("outside")].key)].rename(
        columns={
            "direct": "old_direct",
            "separate": "old_generated",
            "growth": "old_growth",
            "external": "old_external",
        }
    )
    x = x.merge(
        q[
            [
                "key",
                "name",
                "group",
                "hit",
                "direct",
                "free_peak_min_uM",
                "free_peak_max_uM",
                "blood",
                "growth",
            ]
        ],
        on="key",
        validate="m:1",
    )
    x["old_match"] = x.old_direct.gt(OLD).where(x.old_direct.notna())
    x["best_level"] = x.pert_dose.eq(x.groupby("key").pert_dose.transform("max"))
    return x.sort_values(["name", "pert_dose"], ascending=[True, False])


def pairs(q, lv):
    low = lv[lv.best_level][
        [
            "key",
            "pert_dose",
            "old_direct",
            "old_generated",
            "old_external",
            "old_growth",
            "old_match",
        ]
    ]
    v = q.merge(low, on="key", how="left", validate="1:1")
    valid = v.hit.notna() & v.old_direct.notna()
    v["both_genes"] = np.where(valid, v.hit.eq(1) & v.old_direct.gt(OLD), np.nan)
    v["pair_min"] = v.both_genes.where(v.free_peak_min_uM >= 10)
    v["pair_max"] = v.both_genes.where(v.free_peak_max_uM >= 10)
    return v.sort_values("name")


def describe(t):
    return {
        "drugs": len(t),
        "structures": t.ids.count(),
        "scored": t.hit.count(),
        "matched": t.hit.eq(1).sum(),
        "prior": t.target_call.eq("pass").sum(),
        "both_labs": t.repeat.count(),
        "repeated": t.repeat.eq(1).sum(),
        "repeat_check": len(t[t.previous_repeat.eq(1) & t.hit.notna()]),
        "repeat_again": len(t[t.previous_repeat.eq(1) & t.hit.eq(1)]),
        "pattern_check": len(t[t.pattern_match.eq(1) & t.hit.notna()]),
        "pattern_again": len(t[t.pattern_match.eq(1) & t.hit.eq(1)]),
        "same_threshold": t.original_cut.eq(1).sum(),
        "two_targets": len(t[t.hit.eq(1) & t.other_bone.eq(1)]),
        "other_cells": len(t[t.hit.eq(1) & t.closer.eq(True)]),
        "growth_warning": len(t[t.hit.eq(1) & t.growth.eq("warning")]),
        "within": len(t[t.hit.eq(1) & t.free_peak_min_uM.ge(10)]),
        "under_upper": len(t[t.hit.eq(1) & t.free_peak_max_uM.ge(10)]),
        "lower_reading": t.both_genes.count(),
        "both_genes": t.both_genes.eq(1).sum(),
        "pairs_min": t.pair_min.count(),
        "both_min": t.pair_min.eq(1).sum(),
        "pairs_max": t.pair_max.count(),
        "both_max": t.pair_max.eq(1).sum(),
        "secondary": t.estimate.count(),
        "secondary_matches": t.estimate.eq(1).sum(),
    }


def spearman_bootstrap(t):
    s = t[t.repeat.notna()].sort_values("key").reset_index(drop=True)
    families, idx = np.unique(s.family.to_numpy(), return_inverse=True)
    x, y = s.target.to_numpy(), s.direct.to_numpy()

    def rank(a, b):
        return np.corrcoef(rankdata(a), rankdata(b))[0, 1]

    rng = np.random.default_rng(792)
    groups = [np.flatnonzero(idx == j) for j in range(len(families))]
    values = []
    for order in rng.integers(0, len(groups), size=(5000, len(groups))):
        keep = np.concatenate([groups[j] for j in order])
        values.append(rank(x[keep], y[keep]))
    return pd.DataFrame(
        [
            {
                "drugs": len(s),
                "families": len(groups),
                "rho": rank(x, y),
                "lower": np.quantile(values, 0.025),
                "upper": np.quantile(values, 0.975),
            }
        ]
    )


def exposures(q):
    a = read(HERE / "exposure_sources.csv")
    missing = q[q.blood.eq("Unknown") & q.hit.eq(1)]
    if set(missing.key) != set(a.key):
        raise ValueError("Unreviewed gap")
    x = a.merge(
        missing[
            [
                "key",
                "name",
                "group",
                "inchikey",
                "growth",
                "direct",
                "old_direct",
                "both_genes",
            ]
        ],
        on=["key", "name"],
        validate="m:1",
    )
    if len(x) != len(a):
        raise ValueError("Identity disagreement")
    unit = x.unit.map({"ng/mL": 1.0, "pg/mL": 0.001})
    if not unit.isna().equals(x.source_value.isna()):
        raise ValueError("Unit")
    x["reported_uM"] = x.source_value * unit / x.mass_g_mol
    x["lab_over_reported"] = 10 / x.reported_uM
    return x


def individual(q):
    x = read(ROOT / "individual_wells/levels.csv.gz")
    v = x[x.pert_dose.eq(10)].rename(
        columns={
            "direct": "plate_score",
            "separate": "plate_pg",
            "adjusted_direct": "plate_adjusted",
        }
    )
    subset = q[q.group.eq("added")][
        [
            "key",
            "name",
            "coverage",
            "hit",
            "direct",
            "result",
            "blood",
            "growth",
            "free_peak_min_uM",
        ]
    ]
    cols = [
        "key",
        "plates",
        "plate_score",
        "plate_pg",
        "plate_adjusted",
        "accepted_plates",
        "rejected_plates",
    ]
    r = subset.merge(v[cols], on="key", how="left", validate="1:1")
    c = read(ROOT / "individual_wells/cutoffs.csv").set_index("view")
    if r.accepted_plates.notna().any() or not r.plates.dropna().eq(1).all():
        raise ValueError("Unplanned accepted result")
    r["plate_pass"] = r.plate_score.gt(c.loc["direct", "cutoff"]).where(
        r.plate_score.notna()
    )
    r["both"] = r.plate_pass.eq(True) & r.hit.eq(1)
    r["both"] = r.both.where(r.plate_score.notna() & r.hit.notna())
    return r


def main(check):
    verify()
    x = combine()
    lv = levels(x)
    q = pairs(x, lv)
    local = q[q.group != "outside"]
    t = pd.DataFrame(
        [
            {"population": n, **describe(z)}
            for n, z in [
                ("registry", q),
                ("bone", local),
                ("incomplete", local[local.result.eq("Too little data")]),
                (
                    "added incomplete",
                    local[local.group.eq("added") & local.result.eq("Too little data")],
                ),
                *list(q.groupby("group", sort=True)),
            ]
        ]
    )
    save("old_levels.csv", lv, check)
    save("older_wells.csv", individual(q), check)
    save("medicines.csv", q, check)
    save("extra_peaks.csv", exposures(q), check)
    save("populations.csv", t, check)
    save("correlation.csv", spearman_bootstrap(q), check)
    print(
        t[
            [
                "population",
                "drugs",
                "structures",
                "scored",
                "matched",
                "within",
                "pairs_min",
                "both_min",
                "pairs_max",
                "both_max",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
