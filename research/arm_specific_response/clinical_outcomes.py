"""Measure 12-month recovery from documented baseline walking dependence."""

import json
import sys
from pathlib import Path

import pandas as pd
from clinical_result import estimates, threshold

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "functional_response"))
from records import trial_file


def account_for_deaths(frame, result):
    flow = pd.read_csv(ROOT / "death_flow.csv").set_index("arm")
    mortality = {}
    for arm, rows in frame.groupby("arm"):
        src = flow.loc[arm]
        eligible = rows.FAC_T0.lt(4)
        observed = [len(rows), *rows[["FAC_T1", "FAC_T2", "FAC_T3"]].count().tolist()]
        if observed != [
            src.randomized,
            src.post_treatment,
            src.four_weeks,
            src.twelve_months,
        ]:
            raise ValueError("Assessment counts differ from the published flow chart")
        early = rows.FAC_T1.isna() & rows.FAC_T2.isna() & rows.FAC_T3.isna()
        late = rows.FAC_T2.notna() & rows.FAC_T3.isna()
        minimum, maximum = 0, 0
        for pool, losses, deaths in [
            (early, src.early_losses, src.early_deaths),
            (late, src.late_losses, src.late_deaths),
        ]:
            if pool.sum() != losses or not 0 <= deaths <= losses:
                raise ValueError("Cannot reconcile phase-specific dropout and deaths")
            minimum += max(0, int(deaths - (pool & ~eligible).sum()))
            maximum += min(int(deaths), int((pool & eligible).sum()))
        counts = result["arms"][arm]
        mortality[arm] = {
            "reported_deaths": int(src.early_deaths + src.late_deaths),
            "eligible_deaths_minimum": minimum,
            "eligible_deaths_maximum": maximum,
            "alive_and_independent_rate_bounds": [
                counts["documented"] / counts["total"],
                (counts["documented"] + counts["unknown"] - minimum) / counts["total"],
            ],
        }
    result["mortality"] = mortality
    lo, hi = mortality["Usual physical therapy"]["alive_and_independent_rate_bounds"]
    for arm, contrast in result["contrasts_vs_control"].items():
        a, b = mortality[arm]["alive_and_independent_rate_bounds"]
        contrast["alive_and_independent_missingness_bounds"] = [a - hi, b - lo]


def run():
    rows = pd.read_excel(
        trial_file(),
        usecols=[
            "Participant code",
            "Intervention",
            "FAC_T0",
            "FAC_T1",
            "FAC_T2",
            "FAC_T3",
        ],
        engine="openpyxl",
    )
    rows = rows.loc[rows["Participant code"].notna()].set_index("Participant code")
    if (
        not rows.index.is_unique
        or not rows[["FAC_T0", "FAC_T1", "FAC_T2", "FAC_T3"]]
        .stack()
        .isin(range(6))
        .all()
    ):
        raise ValueError("Invalid participant or Functional Ambulation Category")
    frame = rows.rename(columns={"Intervention": "arm"})
    eligible = frame.loc[frame.FAC_T0.lt(4)].copy()
    eligible["response"] = threshold(eligible.FAC_T3, 4)
    result = estimates(
        eligible,
        ["Conventional treadmill", "Adaptability treadmill"],
        "Usual physical therapy",
    )
    result["screening"] = {
        a: {
            "randomized": len(g),
            "already_independent": int(g.FAC_T0.ge(4).sum()),
            "unknown_baseline": int(g.FAC_T0.isna().sum()),
        }
        for a, g in frame.groupby("arm")
    }
    account_for_deaths(frame, result)
    (ROOT / "clinical.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
