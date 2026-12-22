"""Audit the stair-climbing result using the other prespecified functional items."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import blood_pressure_background as br
    import blood_pressure_sensitivity as s
require_local(br, s)
h, b, fx = br.h, br.b, br.fx
P = br.P
files = h.base.files
if h.D != "osteo" or fx.STUDY != "osteo":
    raise ValueError("Wrong project")
PLAN = h.HERE / "BLOOD_PRESSURE_MOBILITY_PLAN.md"
PAIR = ("amlodipine", "valsartan")
LIMITS = ("early", "late", "sustained", "separate", "prior", "women", "bone")
ITEMS = {
    "three_blocks": "WLKDIF",
    "mile": "MILDIF",
    "standing": "STNDIF",
    "bending": "BENDIF",
    "lifting": "LFTDIF",
    "reaching": "RCHDIF",
}
SPECIAL = ("screen", "severe_stairs", "walking_at_start")
TESTS = (*LIMITS, *ITEMS, *SPECIAL)
KEY = ["first", "second", "check"]
OUT = ("mobility_tasks", "mobility_weights", "mobility_panels", "mobility_multiple")
LOCK = P / "mobility.json"
ORIGINAL = fx.endpoint


def adjust(ledger):
    ok = ledger.decision.eq("comparable")
    p = pd.to_numeric(ledger.p.where(ok, 1.0), errors="raise")
    if not p.between(0, 1).all():
        raise ValueError("Missing probability")
    return pd.Series(fx.exams.holm(p.to_numpy(float)), index=ledger.index).where(ok)


def families(values):
    summary = []
    for label, table in (
        ("restricted", h.frozen()["checks"]),
        ("shared", values["background_checks"].loc[lambda df: df.survey.eq(br.HOME)]),
    ):
        q = table[KEY + ["decision", "p"]].copy().reset_index(drop=True)
        tests = list(h.ALL[1:]) + (["separate"] if label == "shared" else [])
        expected = {(a, z, k) for a, z in h.PAIRS for k in tests}
        if (
            len(q) != len(expected)
            or set(q[KEY].itertuples(index=False, name=None)) != expected
        ):
            raise ValueError("Changed test family")
        q["sample"] = label
        q["within"] = adjust(q)
        summary.append(q)
    u = pd.concat(summary, ignore_index=True)
    if len(u) != 225:
        raise ValueError("Changed family size")
    u["together"] = adjust(u)
    return u


def endpoints(v, task):
    if task not in TESTS:
        raise ValueError("Unlisted task")
    if task in LIMITS:
        return ORIGINAL(v, "stairs")
    if task == "screen":
        return fx.eligible(v) & v.WLKLIM1.eq(2), v.WLKLIM3.eq(1).where(
            v.WLKLIM3.isin([1, 2])
        )
    if task == "walking_at_start":
        eligible, outcome = ORIGINAL(v, "stairs")
        return eligible & fx.ability(v, "WLKDIF", 1).eq(1), outcome
    var = ITEMS.get(task, "STPDIF")
    eligible = fx.eligible(v) & fx.ability(v, var, 1).eq(1)
    follow = fx.ability(v, var, 3)
    threshold = 3 if task == "severe_stairs" else 2
    return eligible, follow.ge(threshold).where(follow.notna())


def keep(v, task):
    if task == "early":
        return v.loc[v.year.lt(2016)]
    if task == "late":
        return v.loc[v.year.ge(2016)]
    if task == "sustained":
        return v.loc[v.sustained]
    if task == "prior":
        return v.loc[v.prior]
    if task == "women":
        return v.loc[v.SEX.eq(2)]
    if task == "bone":
        return v.loc[v.bone.eq(1)]
    if task == "separate":
        return v.loc[~v.combo]
    return v


def score(v, clusters, task):
    frame = keep(v, task)

    def select(g, mode):
        if mode != "stairs":
            raise ValueError("Do not change the adjustment")
        return endpoints(g, task)

    with patch.object(fx, "endpoint", select):
        risk, y = select(frame, "stairs")
        shared = b.shared(frame, risk & y.notna())
        row = fx.estimate(shared, clusters, "stairs", {"kind": "background"})
    cols = [
        "first_n",
        "second_n",
        "first_events",
        "second_events",
        "decision",
        "first_effective",
        "second_effective",
        "before",
        "after",
        "unadjusted",
        "first_pct",
        "second_pct",
        "difference",
        "low",
        "high",
        "p",
    ]
    return {"task": task, **{k: row.get(k) for k in cols}}


def tasks(v, clusters):
    rows = pd.DataFrame([score(v, clusters, k) for k in TESTS])
    if len(set(rows.task)) != 16:
        raise ValueError("Incomplete family")
    rows["holm_16"] = adjust(rows)
    return rows


def reproduce(v, clusters, ledger, key):
    table = ledger["background" if key == "main" else "background_checks"]
    part = table.loc[
        table.survey.eq(br.HOME)
        & table["check"].eq(key)
        & table["first"].eq(PAIR[0])
        & table.second.eq(PAIR[1])
    ]
    if len(part) != 1:
        raise ValueError("Ambiguous pair")
    ref = next(part.itertuples())
    result = br.household_rows(v, clusters, key, {"kind": "background"})
    if result["decision"] != "comparable" or ref.decision != "comparable":
        raise ValueError("Original unavailable")
    keys = [
        "first_n",
        "second_n",
        "first_events",
        "second_events",
        "difference",
        "low",
        "high",
        "p",
        "first_pct",
        "second_pct",
        "after",
        "unadjusted",
    ]
    for k in keys:
        np.testing.assert_allclose(
            float(result[k]), float(getattr(ref, k)), rtol=0, atol=1e-9
        )
    return ref._replace(**{k: float(getattr(ref, k)) for k in keys})


def recheck(v, clusters, ref):
    risk, y = ORIGINAL(v, "stairs")
    start = b.shared(v, risk & y.notna())
    weights = []
    for row in s.weightings(start, "stairs", ref, {"task": "stairs"}):
        if row["method"] in (
            "no weighting",
            "survey",
            "equal start",
            "trim high weights",
            "full",
        ):
            weights.append(row)
    good = []
    if len(set(files.YEARS)) != 16 or not set(v.year) <= set(files.YEARS):
        raise ValueError("Incomplete years")
    for year in files.YEARS:
        row = br.household_rows(
            v.loc[v.year.ne(year)].copy(), clusters, "stairs", {"kind": "background"}
        )
        if row["decision"] == "comparable":
            good.append(row)
    differences = [r["difference"] for r in good]
    ranges = {
        "tried": len(files.YEARS),
        "usable": len(good),
        "smallest": min(differences, default=None),
        "largest": max(differences, default=None),
        "reversed": sum(x * ref.difference <= 0 for x in differences),
        "covers_zero": sum(r["low"] <= 0 <= r["high"] for r in good),
    }
    return pd.DataFrame(weights), pd.DataFrame([ranges])


def criterion(v, leave, base):
    if tuple(v.task) != TESTS or len(leave) != 1 or not np.isfinite(base) or not base:
        raise ValueError("Check family and initial sign")
    p = leave.iloc[0]
    all_panels = p.usable == p.tried == 16 and p.reversed == 0
    ok = v.decision.eq("comparable") & (v.difference * base > 0)
    stable = ok[v.task.isin(["early", "late", "separate"])].all()
    corroboration = bool(
        (
            ok & v.task.isin(["three_blocks", "mile", "standing"]) & v.holm_16.lt(0.05)
        ).any()
    )
    return {
        "all_panels": bool(all_panels),
        "periods_and_separate": bool(stable),
        "walking_or_standing": corroboration,
        "follow_up": bool(all_panels and stable and corroboration),
    }


def assemble(cache):
    fx.verify(cache)
    people, rx, clusters = fx.inputs(cache, True)
    population = fx.supplement(cache, people)
    cols = [
        k + str(t)
        for k in ITEMS.values()
        for t in (1, 3)
        if k + str(t) not in population
    ]
    extra = pd.concat(
        [files.fixed(cache, "panel", y, files.KEY + cols) for y in files.YEARS],
        ignore_index=True,
    )
    matched = population.merge(extra, on=files.KEY, how="left", validate="1:1")
    if matched[cols].isna().any().any():
        raise ValueError("Missing interviews")
    v, _ = b.roster(matched, rx, False)
    g = b.contrast(v, *PAIR, files.KEY)
    if g.duplicated(files.KEY).any():
        raise ValueError("Repeated person")
    return g, clusters


def proof():
    paths = [
        Path(__file__),
        Path(s.__file__),
        br.LOCK,
        PLAN,
        h.RECEIPT,
        *(P / (k + ".csv") for k in OUT),
    ]
    return {str(p.relative_to(h.HERE)): h.stamp(p) for p in paths}


def frozen():
    br.frozen()
    receipt = json.loads(LOCK.read_text())
    if receipt["files"] != proof():
        raise ValueError("Changed aggregate")
    return {k: h.read(P / (k + ".csv")) for k in OUT}


def run(cache, check):
    values = br.frozen()
    corrections = families(values)
    g, clusters = assemble(cache)
    reproduce(g, clusters, values, "main")
    ref = reproduce(g, clusters, values, "stairs")
    print("Reproduced original fracture and stair comparisons", flush=True)
    tests = tasks(g, clusters)
    weights, panels = recheck(g, clusters, ref)
    verdict = criterion(tests, panels, ref.difference)
    for k, t in zip(OUT, (tests, weights, panels, corrections), strict=True):
        if set(t) & set(
            files.KEY
            + fx.exams.CLUSTER
            + ["age", "year", "companions", "combo", "drug"]
        ):
            raise ValueError("No participant rows")
        h.publish(P / (k + ".csv"), t, check)
    h.publish(
        LOCK,
        {
            "exploratory": True,
            "first": PAIR[0],
            "second": PAIR[1],
            "files": proof(),
            "rule": verdict,
        },
        check,
    )
    print(verdict, {k: len(v) for k, v in frozen().items()})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
