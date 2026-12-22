"""Post hoc checks for the reported difference in climbing ten steps."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import diabetes_meps as m
require_local(m, m.rank)
if m.D != "osteo" or m.PRIMARY != ("empagliflozin", "sitagliptin"):
    raise ValueError("Different study")
fx, files, sx = m.fx, m.base.files, m.sx
P = m.P
LOCK = P / "mobility.json"
PLAN = m.HERE / "DIABETES_MOBILITY_PLAN.md"
OUT = (
    "mobility_family",
    "mobility_detail",
    "mobility_weights",
    "mobility_influence",
    "mobility_decision",
)
COUNTS = {"copd": 14, "osteo": 16, "alz": 12}
ITEMS = {
    "blocks": "WLKDIF",
    "mile": "MILDIF",
    "standing": "STNDIF",
    "lifting": "LFTDIF",
}
TASKS = (
    *ITEMS,
    "screen",
    "serious",
    "severe_steps",
    "walking_at_start",
    "again",
    "sustained",
    "single",
    "women",
    "bone",
    "early",
    "late",
    "any_fracture",
    "heart",
    "mobility",
    "loop",
)
RULES = ("no weighting", "survey", "equal start", "full", "trim high weights")
LOOP = (
    "bumetanide",
    "torsemide",
    "furosemide",
    "ethacrynic acid",
    "ethacrynate sodium",
)
ORIGINAL = fx.endpoint
KEY = ["kind", "check"]


def correct(t):
    ok = t.decision.eq("comparable")
    if "p" not in t and ok.any():
        raise ValueError("No p values")
    probs = pd.to_numeric(
        t.get("p", pd.Series(index=t.index, dtype=float)).where(ok, 1.0), errors="raise"
    )
    if not probs.between(0, 1).all():
        raise ValueError("Invalid p values")
    return pd.Series(fx.exams.holm(probs.to_numpy()), index=t.index).where(ok)


def families(peers):
    q = json.loads((P / "family.json").read_bytes())
    records = []
    for src in (P, *peers):
        path = src / "survey.json"
        proof = json.loads(path.read_bytes())
        study = proof["disease"]
        if (
            study not in COUNTS
            or m.stamp(path) != q[study]["files"]["diabetes_choice/survey.json"]
            or m.stamp(src / "checks.csv")
            != proof["files"]["current_v17/diabetes_choice/checks.csv"]
        ):
            raise ValueError("Unverified sensitivity results")
        ledger = pd.read_csv(src / "checks.csv", keep_default_na=False)
        if (
            len(ledger) != COUNTS[study]
            or ledger.duplicated(KEY).any()
            or set(ledger.kind) != {"group", "pair"}
        ):
            raise ValueError("Unexpected family")
        ledger["within"] = correct(ledger)
        if "p" not in ledger:
            ledger["p"] = ""
        ledger["study"] = study
        records.append(ledger[["study", *KEY, "decision", "p", "within"]])
    t = pd.concat(records).sort_values(["study", *KEY]).reset_index(drop=True)
    if set(t.study) != set(COUNTS) or len(t) != 42:
        raise ValueError("Need all three studies")
    t["all_projects"] = correct(t)
    return t


def people(cache):
    fx.verify(cache)
    v, rx, clusters = fx.inputs(cache, True)
    u = m.roster(fx.supplement(cache, v), rx)
    extra = [
        "WLKDIF3",
        "MILDIF1",
        "MILDIF3",
        "LFTDIF1",
        "LFTDIF3",
        "STNDIF1",
        "STNDIF3",
        "DFWLKC2",
        "DFWLKC4",
    ]
    aux = pd.concat(
        [
            files.fixed(cache, "panel", y, m.KEY + extra)
            for y in files.YEARS
            if y >= 2013
        ]
    )
    u = u.merge(aux, on=m.KEY, how="left", validate="1:1")
    if u[extra].isna().any().any():
        raise ValueError("Missing survey fields")
    first = m.purchases(rx, 1)
    terms = first.drug.str.split(m.SPLIT, regex=True).explode()
    ids = terms.index[terms.isin(LOOP)].unique()
    exposed = first.loc[ids, m.KEY].drop_duplicates().assign(loop=True)
    u = u.merge(exposed, on=m.KEY, how="left", validate="1:1")
    u["loop"] = u.loop.eq(True)
    return u, clusters


def restrict(v, task):
    if task not in TASKS:
        raise ValueError("Unplanned check")
    if task == "again":
        return v[v.repeat2]
    if task == "sustained":
        return v[v.sustained]
    if task == "single":
        return v[~v.uses_combo]
    if task == "women":
        return v[v.SEX.eq(2)]
    if task == "bone":
        return v[v.bone.eq(1)]
    if task == "heart":
        return v[v.CHDDXY1.eq(2) & v.MIDXY1.eq(2)]
    if task == "early":
        return v[v.year.le(2018)]
    if task == "late":
        return v[v.year.ge(2019)]
    if task == "walking_at_start":
        return v[fx.ability(v, "WLKDIF", 1).eq(1)]
    if task == "mobility":
        v = v.copy()
        for col in ("MILDIF", "STNDIF", "LFTDIF"):
            vals = fx.ability(v, col, 1).fillna(0)
            for level in range(6):
                v[f"uses_{col}_{level}"] = vals.eq(level)
    if task == "loop":
        v = v.assign(uses_loop=v.loop)
    return v


def endpoints(v, task):
    if task not in TASKS:
        raise ValueError("Unplanned check")
    risk = fx.eligible(v) if task != "any_fracture" else pd.Series(True, index=v.index)
    if task == "serious":
        return risk & v.DFWLKC2.eq(2), v.DFWLKC4.eq(1).where(v.DFWLKC4.isin([1, 2]))
    if task == "screen":
        return risk & v.WLKLIM1.eq(2), v.WLKLIM3.eq(1).where(v.WLKLIM3.isin([1, 2]))
    item = ITEMS.get(task, "STPDIF")
    valid = fx.ability(v, item, 1).eq(1)
    y = fx.ability(v, item, 3)
    return risk & valid, y.ge(3 if task == "severe_steps" else 2).where(y.notna())


def score(v, clusters, task, kind):
    v = restrict(v, task)

    def select(x, mode):
        if mode != "stairs":
            raise ValueError("Changed adjustment")
        return endpoints(x, task)

    with patch.object(fx, "endpoint", select):
        data = m.shared(v, "stairs")
        row = fx.estimate(data, clusters, "stairs", {"kind": kind})
        return dict(row, check=task, panels=data.year.nunique())


def baseline(v, clusters, kind, rows):
    (ref,) = rows.loc[rows.kind.eq(kind) & rows.check.eq("stairs")].to_dict("records")
    g = m.shared(v, "stairs")
    a = fx.estimate(g, clusters, "stairs", {"kind": kind})
    if (
        ref["decision"] != "comparable"
        or a["decision"] != ref["decision"]
        or len(g.year.unique()) != int(ref["panels"])
    ):
        raise ValueError("Unexpected stairs evidence")
    for k in (
        "first_n",
        "second_n",
        "first_events",
        "second_events",
        "first_effective",
        "second_effective",
        "difference",
        "low",
        "high",
        "p",
    ):
        np.testing.assert_allclose(float(a[k]), float(ref[k]), atol=1e-10, rtol=0)
    eligible, y = ORIGINAL(g, "stairs")
    measured = g[eligible & y.notna()].copy()
    measured["event"] = 100 * y.loc[measured.index].astype(float)
    if not sx.supported(measured):
        raise ValueError("Inadequate counts")
    weights = []
    for key in RULES:
        res = sx.report(measured, "stairs", key)
        if key == "survey":
            np.testing.assert_allclose(
                res["difference"], a["unadjusted"], atol=1e-10, rtol=0
            )
        if key == "full":
            np.testing.assert_allclose(
                res["difference"], a["difference"], atol=1e-10, rtol=0
            )
        usable = (
            res["balance"] <= 0.15
            and min(res["first_effective"], res["second_effective"]) >= 25
        )
        weights.append(dict(kind=kind, balanced=bool(usable), **res))
    values = []
    years = sorted(g.year.unique())
    for yr in years:
        keep = g[g.year.ne(yr)]
        r = fx.estimate(keep, clusters, "stairs", {"kind": kind})
        if r["decision"] == "comparable":
            values.append(r["difference"])
    influence = {
        "kind": kind,
        "panels": len(years),
        "supported": len(values),
        "minimum": min(values, default=""),
        "maximum": max(values, default=""),
        "flipped": sum(z * a["difference"] <= 0 for z in values),
        "stable": len(years) == len(values)
        and all(z * a["difference"] > 0 for z in values),
    }
    return weights, influence


def check_result(kind, detail, family, weights, influence):
    (row,) = family.loc[
        family.study.eq("osteo") & family.kind.eq(kind) & family.check.eq("stairs")
    ].to_dict("records")
    (w,) = weights.loc[weights.kind.eq(kind) & weights.method.eq("full")].to_dict(
        "records"
    )
    (r,) = influence.loc[influence.kind.eq(kind)].to_dict("records")
    relevant = detail[
        detail.kind.eq(kind) & detail.check.isin(["blocks", "mile", "standing"])
    ]
    if len(relevant) != 3 or relevant.check.nunique() != 3:
        raise ValueError("Missing task")
    flags = {
        "passed_all_tests": bool(row["all_projects"] < 0.05),
        "all_omissions": bool(r["stable"]),
        "low_influence": bool(
            max(w["first_largest_event_pct"], w["second_largest_event_pct"]) < 20
        ),
        "related": bool(
            ((relevant.holm < 0.05) & (relevant.difference * w["difference"] > 0)).any()
        ),
    }
    return dict(kind=kind, **flags, advance=all(flags.values()))


def assemble(cache, peers):
    rows = m.frozen()["checks"]
    family = families(peers)
    v, clusters = people(cache)
    tasks, weights, years = [], [], []
    for spec, kind in ((m.rank.CLASS, "group"), (m.PRIMARY, "pair")):
        frame = m.pair(v, spec)
        w, r = baseline(frame, clusters, kind, rows)
        weights.extend(w)
        years.append(r)
        tasks.extend(score(frame, clusters, t, kind) for t in TASKS)
    detail = pd.DataFrame(tasks)
    if detail.duplicated(KEY).any() or len(detail) != 2 * len(TASKS):
        raise ValueError("Incomplete results")
    detail["holm"] = correct(detail)
    if "difference" not in detail:
        detail["difference"] = np.nan
    w, r = pd.DataFrame(weights), pd.DataFrame(years)
    decisions = pd.DataFrame(
        [check_result(k, detail, family, w, r) for k in ("group", "pair")]
    )
    return family, detail, w, r, decisions


def receipt():
    paths = [
        Path(__file__),
        PLAN,
        m.RECEIPT,
        P / "family.json",
        *(P / (n + ".csv") for n in OUT),
    ]
    return {str(p.relative_to(m.HERE)): m.stamp(p) for p in paths}


def frozen():
    m.frozen()
    if json.loads(LOCK.read_bytes()) != receipt():
        raise ValueError("Changed mobility check")
    return {n: m.read(P / (n + ".csv")) for n in OUT}


def run(cache, peers, check):
    if not cache and not peers:
        frozen()
        print("Saved mobility checks verified")
        return
    if not cache or not peers:
        raise ValueError("Provide survey data and both other result directories")
    for name, t in zip(OUT, assemble(cache, peers), strict=True):
        if set(m.KEY + ["person", "age", "SDMVPSU", "SDMVSTRA", "year"]) & set(t):
            raise ValueError("Aggregate only")
        m.publish(P / (name + ".csv"), t, check)
    m.publish(LOCK, receipt(), check)
    frozen()
    print(
        "Verified both stair estimates and", 2 * len(TASKS), "sensitivity comparisons"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path, nargs="?")
    cli.add_argument("--peers", type=Path, nargs=2)
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
