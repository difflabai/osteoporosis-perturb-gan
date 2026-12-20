"""Compare every fixed cross-tissue ranking with the held bone, airway and neuron plates."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import osteoblast_eval as ev
import transfer_fit as tt
from transfer_fit import AIR, ATP, MEAN, ROOT, ROUND, m, title

PG = m.MAIN
MAIN = title(tt.COMBINED, "all", PG)


def judge(t, summary):
    r = summary[summary.fraction.eq(1)].set_index("rule", verify_integrity=True)
    passed = {k: ev.requirement(t, v) for k, v in r.iterrows()}

    def beats(key):
        row = r.loc[key]

        def other(seed):
            for arm in tt.MASKS:
                if key == title(tt.COMBINED, arm, PG):
                    return title(tt.COMBINED, arm, seed)
            return key

        both = all(
            r.at[seed, "correct"] > r.at[other(seed), "correct"] for seed in m.SEPARATE
        )
        return bool(passed[MAIN] and row.gain_low > 0 and row.extra >= 2 and both)

    omit = {
        title(tt.COMBINED, arm, PG): beats(title(tt.COMBINED, arm, PG))
        for arm in list(tt.MASKS)[1:]
    }
    controls = [
        MEAN,
        AIR,
        ATP,
        *["79 examples / " + k for k in [ev.REVERSE_ALL, ev.REVERSED]],
        *[k for k in tt.METHODS if k not in (PG, *m.SEPARATE)],
    ]
    checks = {name: beats(name) for name in controls}
    return {
        "eligible": len(t),
        "families": t.family.nunique(),
        "warnings": int(t.warn.sum()),
        "warning_families": t.family[t.warn].nunique(),
        "direct": MEAN,
        "primary": MAIN,
        "minimum": passed,
        "improved": checks,
        "omissions": omit,
        "advance": all(checks.values()),
    }


def agreement(t):
    rows = []
    for label, g in [
        ("air", t),
        ("atp", t),
        ("donor1", t),
        ("donor2a", t),
        ("survival", t[t.survival.notna()]),
        ("both", t),
        ("either", t),
    ]:
        if label == "both":
            flag = g.atp_warn & g.air_warn
        elif label == "either":
            flag = g.atp_warn | g.air_warn
        elif label == "survival":
            flag = g.cell_flag.eq(1)
        elif label.startswith("donor"):
            flag = g[label].lt(-1.96)
        else:
            flag = g[label + "_warn"]
        a = (g.warn & flag).sum()
        rows.append(
            {
                "test": label,
                "n": len(g),
                "earlier": flag.sum(),
                "warnings": g.warn.sum(),
                "both": a,
                "earlier_only": flag.sum() - a,
                "bone_only": g.warn.sum() - a,
                "neither": (~g.warn & ~flag).sum(),
                "repeated": a / flag.sum() if flag.sum() else np.nan,
                "rho": spearmanr(-g[label], g.maximum).statistic
                if label in g
                else np.nan,
            }
        )
    return pd.DataFrame(rows)


def levels(t):
    rows = []
    for k, flag, u in [
        ("air", t.air_warn, 5.0),
        ("atp", t.atp_warn, 5.0),
        ("survival", t.cell_flag.eq(1), 2.0),
        ("bone", t.warn, 2.5),
    ]:
        ix = t.survival.notna() if k == "survival" else np.ones(len(t), bool)
        v = t.loc[ix].copy()
        v["low"] = flag[ix]
        label = np.select(
            [
                v.free_peak_min_uM.isna(),
                v.free_peak_min_uM.ge(u),
                v.free_peak_max_uM.ge(u),
            ],
            ["unknown", "at or below", "reference dependent"],
            default="above",
        )
        for group, g in v.groupby(label):
            rows.append(
                {
                    "test": k,
                    "um": u,
                    "estimate": group,
                    "n": len(g),
                    "warnings": g.low.sum(),
                    "bone": g.warn.sum(),
                    "earlier_listing": g.any_listing.sum(),
                }
            )
    return pd.DataFrame(rows)


def internal(t, z, top, draws=ev.DRAWS):
    # Neither hFOB nor the target tissue's own measurement may enter a source rule.
    out = []
    for src in tt.STUDIES:
        test = t.assign(warn=t[src + "_warn"])
        primary = title(src, "all", PG)
        names = [title(src, arm, k) for arm in tt.MASKS for k in tt.METHODS]
        names += (
            [ATP, tt.CELL]
            if src == "air"
            else [AIR, "Airway donor 1", "Airway donor 2", "Neuron network"]
        )
        names += ["Counts", "Count at 3.33", "Count at 10", "Random"]
        for f in m.FRACTIONS:
            row = ev.overview(test, z, names, f, primary, top, draws).assign(
                receiver=src
            )
            out.append(row)
    return pd.concat(out, ignore_index=True)


def folds(t, z, top, names):
    q = z[z.fraction.eq(1)].set_index("key", verify_integrity=True)
    rows = []
    sel = top[top.fraction.eq(1)]
    for k, g in t.groupby("fold"):
        a = ev.panel(g, q, names, str(k))
        lists = sel[sel.fold.eq(k)].groupby("rule").key.agg(set)
        a["hits"] = [g.loc[g.key.isin(lists[key]), "warn"].sum() for key in names]
        rows.append(a)
    return pd.concat(rows, ignore_index=True)


def run(folder, check):
    wells = ev.measured(folder)
    v, z, top = tt.frozen()
    t = ev.merge(v, ev.target(wells))
    names = tt.rules(z)
    tables = [ev.overview(t, z, names, f, MAIN, top) for f in m.FRACTIONS]
    summary = pd.concat(tables, ignore_index=True)
    compare = ev.overview(t, z, names, 1, MEAN, top)
    decision = judge(t, summary)
    additional = {
        "strict": t.strict,
        "original": t.earlier,
        "extra": ~t.earlier,
        "survival": t.survival.notna(),
        "survival strict": t.survival.notna() & t.survival_strict,
        "all listings": t.any_listing,
    }
    extra = ev.sensitivities(t, z, top, names, wells, additional)
    x = extra[extra.panel.eq("full")].set_index("rule").loc[names]
    np.testing.assert_allclose(x.correct, tables[-1].correct, atol=1e-13)
    by_group = folds(t, z, top, names)
    np.testing.assert_array_equal(
        by_group.groupby("rule").hits.sum().loc[names], tables[-1].found
    )
    subset = t[t.survival.notna()].copy()
    if len(subset) != 399:
        raise ValueError("Survival subset")
    selected = [AIR, ATP, MEAN, tt.CELL, MAIN, "Counts", "Neuron network"]
    aligned = (
        z[z.fraction.eq(1)]
        .set_index("key", verify_integrity=True)
        .loc[subset.key, selected]
    )
    score, draw, num = ev.simulation(subset, aligned.to_numpy())
    low, high = ev.limit(draw)
    survival = pd.DataFrame(
        {
            "rule": selected,
            "n": len(subset),
            "pairs": num,
            "correct": score,
            "low": low,
            "high": high,
        }
    )
    data = {
        "decision.json": decision,
        "internal.csv": internal(t, z, top),
        "exposure.csv": levels(t),
        "direct.csv": compare,
        "overlap.csv": agreement(t),
        "survival.csv": survival,
        "sensitivity.csv.gz": extra,
        "groups.csv": by_group,
    }
    ev.publish(t, top, summary, data, ROOT, ROUND, check)
    print(
        len(t),
        int(t.warn.sum()),
        int(t.severe.sum()),
        t.family[t.warn].nunique(),
        decision["advance"],
    )
    print(
        tables[-1][tables[-1].rule.isin([MAIN, MEAN, AIR, ATP, *tt.AUGMENT])][
            ["rule", "correct", "low", "high", "found"]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.folder, a.check)
