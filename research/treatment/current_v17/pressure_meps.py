"""Compare fracture records in MEPS. Export only thresholded aggregates."""

import argparse
from pathlib import Path

import pandas as pd

from iteration_scope import local_imports

with local_imports():
    from pressure_survey import BLOCK, COMPARATORS, DRUGS, OTHER, rank, survey_imports

with survey_imports("follow_up_groups"):
    import effects as fx
    from baseline import GROUPS, KEY, rosters

if (
    fx.STUDY != "osteo"
    or fx.HERE != rank.HERE.parent / "follow_up_groups"
    or Path(fx.previous.__file__).resolve()
    != rank.HERE.parent / "daily_function" / "compare.py"
):
    raise ValueError("Wrong study")

MODES = ["main", "limb", "women", "early", "late", "sustained", "stairs"]


def groups():
    # Remove every study ingredient from every adjustment class *before*
    # counting other purchases. Otherwise uses_ace would reveal lisinopril.
    g = GROUPS.copy()
    for k in ["reference", "others", "extra_exclusions"]:
        g[k] = g[k].map(lambda v: " ".join(w for w in v.split() if w not in BLOCK))
    if (g.group == "bp").any():
        raise ValueError("Repeated group")
    g.loc[len(g)] = ["bp", DRUGS[0], " ".join(DRUGS[1:]), OTHER, "pressure"]
    return g


def users(people, rx):
    (v,) = [s for r, s in rosters(people, rx, groups()) if r.group == "bp"]
    v = v[v.fracture.eq(0)].drop(columns="uses_bp").copy()
    if (
        v.duplicated(KEY).any()
        or not v.drug.isin(DRUGS).all()
        or not v.HIBPDXY1.eq(1).all()
        or not v.age.ge(65).all()
    ):
        raise ValueError("Unexpected baseline")
    v["first"] = v.drug.eq(rank.HCT).astype(int)
    return v


def run(cache, check):
    rank.frozen()
    fx.verify(cache)
    people, rx, clusters = fx.inputs(cache, True)
    v = users(fx.supplement(cache, people), rx)
    rows = []
    for alt in COMPARATORS:
        pair = v[v.drug.isin([rank.HCT, alt])]
        for mode in MODES:
            rows.append(
                fx.estimate(
                    pair,
                    clusters,
                    mode,
                    {"kind": "MEPS", "first": rank.HCT, "second": alt},
                )
            )
    result = pd.DataFrame(rows)
    rank.publish(rank.P / "fractures.csv", result, check)
    print(
        result[["second", "check", "first_n", "second_n", "decision"]].to_string(
            index=False
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
