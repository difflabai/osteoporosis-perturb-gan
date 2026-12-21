"""Use the frozen chemical predictions for the glucose-vs-fall question."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import additional_rank as r
    from additional_rank import HERE, prep, previous, publish, read, stamp
require_local(prep, r, previous)
P = HERE / "fall_risk"
PLAN = HERE / "FALL_RISK_PLAN.md"
ROSTER = P / "arms.csv"
METHODS = ["clinical", "balanced_generated", "balanced_direct", "balanced_projected"]
DPP = {"linagliptin", "sitagliptin", "saxagliptin", "omarigliptin", "alogliptin"}
SU = {"glipizide", "glimepiride"}
FILES = ["protocols.csv", "choices.csv"]
LOCK = P / "lock.json"


def groups():
    if (
        stamp(PLAN)
        != "b1cda310b8bc4b5d5f0a250f68a2f20ffb61fdc62f3bf75260eb91b7dded650e"
        or stamp(ROSTER)
        != "fa1af1d3f6e9e253b4c14e98df68d77b5600f97d0d30c3db3f34a3f800624d93"
    ):
        raise ValueError("Roster changed")
    t = read(ROSTER)
    if (
        t.series.value_counts().to_dict()
        != {"discovery": 1, "repeat": 2, "other": 11, "open": 1}
        or not t.trial.is_unique
        or set(t.left) != DPP
        or set(t.right) != SU
    ):
        raise ValueError("Changed trial set")
    for q in t.itertuples():
        if set(prep.ids(q.a)) & set(prep.ids(q.b)):
            raise ValueError("Reused arm")
    return t


def protocol(t, records):
    rows = []
    for a in t.itertuples():
        b = records[a.trial]
        p = b["protocolSection"]
        d = p["designModule"]
        i = d["designInfo"]
        mask = i["maskingInfo"]["masking"]
        e = b["resultsSection"]["adverseEventsModule"]
        if (
            i["allocation"] != "RANDOMIZED"
            or i["interventionModel"] != "PARALLEL"
            or d["enrollmentInfo"]["type"] != "ACTUAL"
            or (mask == "NONE") != (a.series == "open")
            or mask not in ["DOUBLE", "TRIPLE", "QUADRUPLE", "NONE"]
        ):
            raise ValueError("Allocation changed")
        left, right = prep.identify(e, a)
        if a.trial == "NCT00309608" and "5 mg" not in left:
            raise ValueError("Unplanned dose")
        if a.trial == "NCT01794143" and "run-in" in (left + right).lower():
            raise ValueError("Open study run-in")
        rows.append(
            {
                "trial": a.trial,
                "updated": p["statusModule"]["lastUpdatePostDateStruct"]["date"],
                "mask": mask,
                "enrolled": d["enrollmentInfo"]["count"],
                "window": e.get("timeFrame", ""),
                "left_group": left,
                "right_group": right,
                "threshold": e.get("frequencyThreshold", ""),
                "previous": a.trial in set(prep.arms().trial),
                "title": p["identificationModule"]["briefTitle"],
            }
        )
    return t.merge(pd.DataFrame(rows), on="trial", validate="1:1")


def choices(t, old, new):
    rows = []
    v = pd.concat(
        [old[old.drug.isin(DPP)], new[new.drug.isin(SU)]], ignore_index=True
    ).set_index("drug", verify_integrity=True)
    if set(v.index) != DPP | SU or not v.molecule.all():
        raise ValueError("Missing drug")
    for q in t.itertuples():
        for k in METHODS:
            a, b = (
                (np.nan, np.nan)
                if k == "clinical"
                else (float(v.loc[q.left, k]), float(v.loc[q.right, k]))
            )
            if k != "clinical" and not np.isfinite([a, b]).all():
                raise ValueError("Missing score")
            pick = q.left if k == "clinical" or a > b else q.right if b > a else "tie"
            rows.append(
                {
                    "trial": q.trial,
                    "series": q.series,
                    "left": q.left,
                    "right": q.right,
                    "method": k,
                    "x": a,
                    "y": b,
                    "preferred": pick,
                }
            )
    return pd.DataFrame(rows)


def receipt():
    paths = [
        PLAN,
        ROSTER,
        HERE / "fall_risk_panel.py",
        previous.LOCK,
        r.LOCK,
        *[P / f for f in FILES],
    ]
    return {str(x.relative_to(HERE)): stamp(x) for x in paths}


def frozen():
    if json.loads(LOCK.read_bytes()) != receipt():
        raise ValueError("Changed inputs")
    return [read(P / f) for f in FILES]


def run(cache, check):
    t = groups()
    panel = protocol(t, prep.earlier.label_rows(cache, set(t.trial)))
    old = previous.frozen()[0]
    new, c, _ = r.frozen()
    selected = choices(t, old, new)
    overlap = selected.merge(
        c[["trial", "method", "preferred"]],
        on=["trial", "method"],
        validate="one_to_one",
        suffixes=("", "_prior"),
    )
    if not len(overlap) or not overlap.preferred.eq(overlap.preferred_prior).all():
        raise ValueError("Previous prediction changed")
    for name, v in zip(FILES, [panel, selected], strict=True):
        publish(P / name, v, check)
    publish(LOCK, receipt(), check)
    frozen()
    print(len(panel), "trials", len(overlap), "prior choices")
    print(
        selected.pivot(index="trial", columns="method", values="preferred").to_string()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
