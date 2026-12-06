"""Relate mobility change to walking supervision and fall diaries with known exposure."""

import sys

import numpy as np
import pandas as pd
from common import PREVIOUS, TRIAL, crosstab, write

sys.path.insert(0, str(PREVIOUS))
from prepare import fetch, keyed


def collateral(trial, forecasts):
    raw = (
        pd.read_excel(
            fetch(TRIAL["target"]),
            usecols=[
                "Participant code",
                "Nr of falls",
                "Follow-up time in yrs",
                "Fallers",
            ],
        )
        .dropna(subset=["Participant code"])
        .set_index("Participant code")
    )
    nfalls = pd.to_numeric(raw["Nr of falls"])
    faller = raw.Fallers.map({"Faller": True, "non-faller": False})
    exposure = pd.to_numeric(raw["Follow-up time in yrs"])
    if not (
        nfalls.notna().equals(faller.notna())
        and nfalls.notna().equals(exposure.notna())
        and (nfalls.dropna().gt(0) == faller.dropna()).all()
        and exposure.dropna().gt(0).all()
    ):
        raise ValueError("Inconsistent fall diary information")
    extra = pd.DataFrame({"faller": faller, "falls": nfalls, "years": exposure})
    d = trial.merge(keyed(extra, "target"), on="key", validate="one_to_one")
    d["needs_supervision"] = d.ambulation.lt(4).where(d.ambulation.notna())
    write(
        pd.DataFrame(crosstab(d, "needs_supervision") + crosstab(d, "faller")),
        "collateral.csv",
    )
    # Rank all people with a starting score before checking who returned diaries.
    pred = forecasts[forecasts.method == "primary_anchored"].sort_values(
        ["risk", "key"], ascending=[False, True]
    )
    top = pred.key.iloc[: (len(pred) + 1) // 2]
    d["priority"] = np.select(
        [d.earlier.isna(), d.key.isin(top)],
        ["no baseline", "higher risk"],
        "lower risk",
    )
    rows = []
    for factor in ("arm", "priority"):
        for label, g in d.groupby(factor):
            years = g.years.sum(min_count=1)
            falls = g.falls.sum(min_count=1)
            rows.append(
                {
                    "grouping": factor,
                    "group": label,
                    "people": len(g),
                    "diaries": g.faller.count(),
                    "fallers": g.faller.sum(min_count=1),
                    "falls": falls,
                    "person_years": years,
                    "falls_per_year": falls / years,
                }
            )
    write(pd.DataFrame(rows), "diaries.csv")
