"""Verify supplementary BONE ZONE forecasts fixed before target results."""

import argparse
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from prospective.evaluate import decimal_value, forecast, render
from risk_readout.calibrate import read


def forecasts():
    estimates = forecast()
    trials = {}
    for r in read(HERE / "observed.csv"):
        trials.setdefault(r["trial"], {})[r["arm"]] = int(r["events"]) / int(r["total"])
    for trial, arms in trials.items():
        estimates[trial + " year 1"] = arms["active"] / arms["placebo"]
    source = read(HERE / "development.csv")
    pooled = sum(int(r["events"]) for r in source) / sum(
        int(r["total"]) for r in source
    )
    shrunk = {
        r["arm"]: (int(r["events"]) / int(r["total"]) + pooled) / 2 for r in source
    }
    estimates["HORIZON half pooled"] = shrunk["active"] / shrunk["placebo"]
    risks = {"active": [], "placebo": []}
    for seed in (22, 251):
        rows = [
            r
            for r in read(HERE / f"vertebral_fracture_primary_{seed}.csv")
            if r["weights"] == "separate"
        ]
        if sorted(r["arm"] for r in rows) != ["active", "placebo"]:
            raise ValueError("Missing a frozen arm or duplicated seed result")
        for row in rows:
            risks[row["arm"]].append(float(row["risk_positive"]))
    estimates["enriched separate"] = mean(risks["active"]) / mean(risks["placebo"])
    return estimates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--estimate", type=decimal_value, help="Matching published 12-month risk ratio"
    )
    args = parser.parse_args()
    estimates = forecasts()
    if (HERE / "bone_zone_forecasts.csv").read_bytes() != render(estimates).encode():
        raise ValueError("Forecasts differ from the locked table")
    candidate = estimates["enriched separate"]
    lower = max(x for x in estimates.values() if x < candidate)
    higher = min(x for x in estimates.values() if x > candidate)
    print(
        f"Enriched forecast {candidate:.6f}. Strictly closest for ratios between {(candidate + lower) / 2:.6f} and {(candidate + higher) / 2:.6f}."
    )
    if args.estimate is not None:
        if not args.estimate.is_finite() or args.estimate < 0:
            parser.error("Use a finite nonnegative risk ratio")
        for name, predicted in estimates.items():
            print(f"{name} absolute error {abs(predicted - float(args.estimate)):.6f}")


if __name__ == "__main__":
    main()
