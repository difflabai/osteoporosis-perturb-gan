"""Public MEPS design for year-two non-head fracture records after an initial prescription."""

import argparse
import json
import sys
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import fall_risk_panel as panel
    from fall_risk_panel import HERE, P, publish, stamp
require_local(panel)
BASE = HERE.parent
DPP = {"linagliptin", "alogliptin", "sitagliptin", "saxagliptin"}
SU = {"glipizide", "glimepiride", "glyburide"}
EXTRA = {
    "chlorpropamide",
    "tolazamide",
    "tolbutamide",
    "acetohexamide",
    "gliclazide",
    "glibenclamide",
}
TRACK = {
    "insulin": r"\binsulin\b",
    "metformin": r"\bmetformin\b",
    "sglt": r"\b\w+gliflozin\b",
    "incretin": r"\b(?:\w+glutide|exenatide|lixisenatide|tirzepatide)\b",
    "other_glucose": r"\b(?:acarbose|miglitol|pramlintide|repaglinide|nateglinide)\b",
}
OUT = P / "survey.csv"
LOCK = P / "survey.json"


@contextmanager
def study_imports():
    # The model and MEPS projects each have their own cohorts.py.
    modules = [
        "cohorts",
        "files",
        "baseline",
        "effects",
        "followup",
        "compare",
        "select_users",
        "exams",
    ]
    previous = {k: sys.modules.pop(k) for k in modules if k in sys.modules}
    with local_imports():
        try:
            sys.path.insert(0, str(BASE / "follow_up_groups"))
            yield
        finally:
            for k in modules:
                sys.modules.pop(k, None)
            sys.modules.update(previous)


with study_imports():
    import effects as fx
    import select_users as sel
    from baseline import GROUPS, rosters

exams = fx.exams
if (
    fx.STUDY != "osteo"
    or fx.HERE != BASE / "follow_up_groups"
    or Path(fx.previous.__file__).resolve() != BASE / "daily_function" / "compare.py"
    or sel.HERE != BASE / "survey_exams"
    or exams.STUDY != "osteo"
):
    raise ValueError("Wrong cohort code")


def groups():
    g = GROUPS[GROUPS.group != "sulfonylurea"].copy().reset_index(drop=True)
    for x in g.itertuples():
        if set((x.reference + " " + x.others + " " + x.extra_exclusions).split()) & (
            SU | DPP | EXTRA
        ):
            raise ValueError("Study drug in covariates")
    g.loc[len(g)] = [
        "dpp_su",
        "linagliptin",
        " ".join(sorted((DPP | SU) - {"linagliptin"})),
        " ".join(sorted(EXTRA)),
        "diabetes",
    ]
    return g


def add_meds(x, rx):
    initial = rx[rx.PURCHRD.eq(1)]
    for name, pattern in TRACK.items():
        col = "uses_" + name
        if col in x:
            raise ValueError("Repeated marker")
        keys = initial.loc[
            initial.drug.str.contains(pattern, na=False), fx.KEY
        ].drop_duplicates()
        x = x.merge(
            keys.assign(**{col: 1}), how="left", on=fx.KEY, validate="one_to_one"
        )
        x[col] = x[col].fillna(0)
    return x


def select(v):
    x = (
        v[v.year.between(2012, 2023) & v.fracture.eq(0)]
        .drop(columns="uses_dpp_su")
        .copy()
    )
    if (
        not (x.age.ge(65) & x.diabetes.eq(1) & x.drug.isin(SU | DPP)).all()
        or "uses_sulfonylurea" in x
    ):
        raise ValueError("Wrong cohort")
    x["first"] = x.drug.isin(DPP).astype(int)
    return x


def groups_for_check(x):
    yield "all", "main", x
    yield "2012-16", "period", x[x.year.le(2016)]
    yield "2017-23", "period", x[x.year.ge(2017)]
    for mode in ["limb", "stairs", "women", "women_bone", "sustained"]:
        yield mode, mode, x
    yield "other members", "other", x[~x.drug.isin(["linagliptin", "glimepiride"])]
    yield "no insulin", "subset", x[x.uses_insulin.eq(0)]


def survey(cache):
    fx.verify(cache)
    people, rx, clusters = fx.inputs(cache, True)
    people = fx.supplement(cache, people)
    (v,) = [v for row, v in rosters(people, rx, groups()) if row.group == "dpp_su"]
    d = select(v)
    cohort = add_meds(d, rx)
    if len(cohort) != len(d):
        raise ValueError("Changed population")
    out = []
    for name, mode, t in groups_for_check(cohort):
        out.append(
            fx.estimate(t, clusters, mode, {"comparison": name, "kind": "drug class"})
        )
    return pd.DataFrame(out)


def receipt():
    files = [OUT, panel.LOCK, HERE / "fall_risk_survey.py"]
    for folder, names in {
        "follow_up_groups": "baseline.py followup.py effects.py",
        "daily_function": "cohorts.py files.py sources.csv design.json compare.py",
        "survey_exams": "groups.csv exams.py select_users.py",
    }.items():
        files.extend(BASE / folder / name for name in names.split())
    return {str(k.relative_to(BASE)): stamp(k) for k in files}


def frozen():
    if json.loads(LOCK.read_bytes()) != receipt():
        raise ValueError("Survey data or methods changed")
    return pd.read_csv(OUT)


def run(cache, check):
    panel.frozen()
    publish(OUT, survey(cache), check)
    publish(LOCK, receipt(), check)
    print(
        frozen()
        .reindex(
            columns=[
                "comparison",
                "first_n",
                "second_n",
                "decision",
                "difference",
                "low",
                "high",
            ]
        )
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
