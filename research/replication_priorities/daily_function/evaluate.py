"""Test whether a fracture forecast adds to measured three-year functional effects."""

import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import read, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    source = read(ROOT / "fit.csv")
    measured = {
        (r["baseline_vertebral_fracture"], r["outcome"]): r
        for r in read(ROOT / "horizon.csv")
    }
    fracture = {
        r["method"]: float(r["estimate"])
        for r in read(ROOT.parent / "prospective" / "forecasts.csv")
    }
    scored, differences = [], []
    for row in source:
        name = row["outcome"]
        fitted_effect = float(row["placebo_days"]) - float(row["active_days"])
        reference_rr = float(row["morphometric_fracture_rr"])
        # Scale the measured FIT functional difference by predicted versus observed fracture reduction.
        predictions = {"no benefit": 0, "FIT functional difference": fitted_effect}
        for method in ("primary", "challenger", "pooled"):
            predictions[method + " scaled FIT"] = (
                fitted_effect * (1 - fracture[method]) / (1 - reference_rr)
            )
        target = float(measured["yes", name]["days_averted"])
        for method, prediction in predictions.items():
            scored.append(
                [
                    name,
                    method,
                    f"{prediction:.5f}",
                    f"{target:.1f}",
                    f"{abs(target - prediction):.5f}",
                ]
            )
        yes, no = (measured[stratum, name] for stratum in ("yes", "no"))
        contrast = float(yes["days_averted"]) - float(no["days_averted"])
        # Independent baseline groups. Recover standard errors from rounded two-sided 95% intervals.
        half = math.hypot(
            *[(float(r["upper95"]) - float(r["lower95"])) / 2 for r in (yes, no)]
        )
        differences.append(
            [
                name,
                f"{contrast:.2f}",
                f"{contrast - half:.2f}",
                f"{contrast + half:.2f}",
            ]
        )
    table(
        ROOT / "scores.csv",
        [
            "outcome",
            "method",
            "predicted_days_averted",
            "reported_days_averted",
            "absolute_error_days",
        ],
        scored,
        args.write,
    )
    table(
        ROOT / "subgroup_differences.csv",
        ["outcome", "yes_minus_no_days_averted", "approx_lower95", "approx_upper95"],
        differences,
        args.write,
    )


if __name__ == "__main__":
    main()
