"""Score the family-held-out assay predictions and each training-size check."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

import osteoblast_eval as ev
import within_fit as w
from within_fit import MAIN, ROOT, ROUND, b, m, mix, s


def report(summary):
    z = summary[summary.fraction.eq(1)].set_index("rule", verify_integrity=True)
    a = z.loc[MAIN]
    seed_names = [w.FULL + " / " + name for name in mix.SEEDS]
    baseline = m.MEASURED
    enough = bool(
        a.correct >= 0.60 and a.low > 0.50 and z.loc[seed_names].correct.min() > 0.50
    )

    def beat(label):
        r = z.loc[label]
        return bool(enough and r.gain_low > 0 and a.found >= r.found + 2)

    controls = [
        baseline,
        w.FULL + " / " + mix.BASE,
        w.FULL + " / " + mix.LOCAL,
        w.FULL + " / " + mix.RANDOM,
        w.NOGEN + " / " + mix.PG,
        w.NOCELL + " / " + mix.PG,
    ]
    return {
        "primary": MAIN,
        "basic": enough,
        "lab_gain": beat(baseline),
        "advantage": {k: beat(k) for k in controls},
        "all": all(map(beat, controls)),
    }


def load(folder):
    panel, z, picks = w.frozen()
    wells = ev.measured(folder)
    t = ev.merge(b.lab.frozen(), ev.target(wells))
    pd.testing.assert_frame_equal(panel[["key", "family"]], t[["key", "family"]])
    t["fold"] = panel.fold
    pd.testing.assert_frame_equal(
        t.drop(columns="fold"), s.table(b.ROOT / "outcomes.csv"), check_exact=True
    )
    if not t.key.is_monotonic_increasing or not t.key.is_unique:
        raise ValueError("Order")
    z = z.sort_values(["fraction", "key"], ignore_index=True)
    picks = picks.rename(columns={"id": "key"})
    return t, z, picks, wells


def splits(t, z, picks, names):
    base = z[z.fraction.eq(1)].set_index("key", verify_integrity=True)
    sel = picks[picks.fraction.eq(1)]
    items = []
    for k, g in t.groupby("fold"):
        q = ev.panel(g, base, names, str(k))
        by = sel[sel.fold.eq(k)].groupby("rule").key.agg(set)
        q["hits"] = [g.loc[g.key.isin(by[key]), "warn"].sum() for key in names]
        items.append(q)
    return pd.concat(items, ignore_index=True)


def run(folder, check):
    t, z, picks, wells = load(folder)
    tables = []
    for f, q in z.groupby("fraction"):
        names = w.rules(q)
        if MAIN not in names:
            raise ValueError("Missing primary")
        tables.append(ev.overview(t, q, names, f, MAIN, picks))
    summary = pd.concat(tables, ignore_index=True)
    names = w.rules(z[z.fraction == 1])
    families = t.loc[t.warn, "family"].unique()
    more = {"without family " + label: t.family.ne(label) for label in sorted(families)}
    more.update(
        {
            "any prior measurement": t.image | t.rna | t["count"],
            "no prior measurements": ~(t.image | t.rna | t["count"]),
            "cell counts": t["count"],
            "image": t.image,
        }
    )
    extras = ev.sensitivities(t, z, picks, names, wells, more)
    prior = extras[extras.panel.eq("full")].set_index("rule").loc[names]
    np.testing.assert_allclose(prior.correct, tables[-1].correct, atol=1e-13)
    detail = splits(t, z, picks, names)
    np.testing.assert_array_equal(
        detail.groupby("rule").hits.sum().loc[names], tables[-1].found
    )
    audit = report(summary)
    base = t[
        [
            "key",
            "family",
            "name",
            "fold",
            "maximum",
            "warn",
            "all_warn",
            "severe",
            "n",
            "listed",
        ]
    ]
    chosen = picks.merge(base, on=["key", "fold"], validate="m:1")
    y = chosen.groupby(["fraction", "rule"]).warn.sum()
    np.testing.assert_array_equal(
        y.reindex(summary.set_index(["fraction", "rule"]).index), summary.found
    )
    labels = pd.DataFrame({"id": t.key, "outcome": np.where(t.warn, "pass", "fail")})
    for dest, entry in [
        ("summary.csv", summary),
        ("groups.csv", detail),
        ("sensitivity.csv.gz", extras),
        ("results.csv.gz", chosen),
        ("decision.json", audit),
    ]:
        s.save(ROOT / dest, entry, check)
    s.save(ROUND / "outcomes.csv", labels, check)
    print(audit)
    print(
        tables[-1]
        .loc[
            tables[-1].rule.isin(
                [
                    MAIN,
                    m.MEASURED,
                    m.FITTED,
                    w.SIGNED + " / " + mix.PG,
                    w.FULL + " / " + mix.BASE,
                    w.NOCELL + " / " + mix.PG,
                ]
            ),
            ["rule", "correct", "low", "high", "found"],
        ]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
