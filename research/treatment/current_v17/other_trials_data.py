"""Reconstruct the additional comparisons and freeze training exclusions."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import linked_data as prior
    import linked_fit as a
    from linked_fit import HERE, publish, read, stamp
require_local(prior, a)

OUT = HERE / "other_trials"
PLAN = HERE / "OTHER_TRIALS_PLAN.md"

ROOT = HERE.parent / "fractures"
FILES = [
    ROOT / "original.csv",
    ROOT / "validation_inputs.csv",
    ROOT / "original_errors.csv",
]


def ratio(row):
    if row.measure == "by_dose":
        return None
    if row.measure == "reported":
        return float(row.reported_or)
    if row.measure == "rounded":
        a, b = float(row.active_proportion), float(row.control_proportion)
    elif row.measure == "counts":
        a = float(row.active_events) / float(row.active_n)
        b = float(row.control_events) / float(row.control_n)
    else:
        raise ValueError("Unknown outcome")
    if not (0 < a < 1 and 0 < b < 1):
        raise ValueError("Bad odds")
    return a * (1 - b) / (b * (1 - a))


def extract(cache):
    orig, panel, earlier = map(read, FILES)
    trial = panel[(panel["sample"] == "other") & (panel.comparison == "PBO")]
    if len(trial) != 8 or set(trial.trial) != set(orig.trial):
        raise ValueError("Missing trial")
    data = trial.merge(orig, validate="1:1", on="trial")
    check = earlier[
        (earlier.analysis == "clinical") & (earlier.measure_of_effect == "odds_ratio")
    ].set_index("trial", verify_integrity=True)
    rows = []
    for u in data.itertuples():
        odds = ratio(u)
        if odds is None:
            continue
        if odds <= 0 or not np.isclose(odds, check.at[u.trial, "recorded"], rtol=1e-6):
            raise ValueError("Original report changed")
        rows.append(
            {
                "trial": u.trial,
                "drug": u.drug,
                "key": u.drug,
                "x": u.bmd,
                "y": -np.log(odds),
                "ratio": odds,
                "design": "placebo",
                "visit": str(u.months) + " months",
                "density": u.density,
                "source": u.source,
                "locator": u.locator,
                "measure": u.measure,
            }
        )
    if len(rows) != 7:
        raise ValueError("Missing report")
    data["status"] = np.where(data.measure == "by_dose", "skip", "retain")
    return pd.DataFrame(rows), data, set(trial.drug), set(trial.drug)


def build(cache, check):
    data, review, exclude, names = extract(cache)
    train = a.panel()
    if set(review.trial) & set(train.trial) or not data.trial.is_unique:
        raise ValueError("Duplicate trial")
    omit = train.key.isin(exclude) | train.drug.isin(names)
    if not omit.any() or train.loc[~omit, "key"].nunique() < 3:
        raise ValueError("Coverage changed")
    marked = train[["trial", "key", "drug"]].assign(included=~omit)
    for k, f in [
        ("review", review),
        ("pairs", data),
        ("training", marked),
        ("query", data[["trial", "key", "drug", "x"]]),
    ]:
        publish(OUT / (k + ".csv"), f, check)
    sources = [
        *FILES,
        a.OUT / "pairs.csv",
        HERE / "linked_data.py",
        HERE / "other_trials_data.py",
        PLAN,
    ]
    publish(
        OUT / "selection.json",
        {
            "sources": {str(p.relative_to(HERE.parent)): stamp(p) for p in sources},
            "names": sorted(names),
            "keys": sorted(exclude),
            "training_drugs": int(train.loc[~omit, "key"].nunique()),
            "excluded_drugs": sorted(set(train.loc[omit, "drug"])),
            "comparisons": len(review),
            "retained": len(data),
        },
        check,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path, nargs="?")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    build(args.cache, args.check)
