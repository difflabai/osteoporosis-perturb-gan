"""Recover vertebral fracture risks and compare one-year versus two-year effects."""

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
    visits = read(ROOT / "visits.csv")
    frozen = {
        row["method"]: float(row["estimate"])
        for row in read(ROOT.parent / "prospective" / "forecasts.csv")
    }
    endpoints = {r["trial"]: r for r in visits if r["months"] == "24"}
    results = []
    for row in visits:
        trial, months = row["trial"], int(row["months"])
        active, control = (
            float(row[k]) for k in ("zoledronic_acid_pct", "placebo_pct")
        )
        end = endpoints[trial]
        estimates = [
            100 * (1 - (1 - float(end[k]) / 100) ** (months / 24))
            for k in ("zoledronic_acid_pct", "placebo_pct")
        ]
        expected_difference = estimates[1] - estimates[0]
        results.append(
            [
                trial,
                months,
                f"{active / control:.4f}",
                f"{control - active:.2f}",
                f"{estimates[0]:.3f}",
                f"{estimates[1]:.3f}",
                f"{expected_difference:.3f}",
            ]
        )
    table(
        ROOT / "timecourse.csv",
        [
            "trial",
            "months",
            "risk_ratio_from_rounded_arms",
            "observed_difference_pp",
            "constant_hazard_treated_pct_from_24m",
            "constant_hazard_placebo_pct_from_24m",
            "constant_hazard_difference_pp",
        ],
        results,
        args.write,
    )
    zone = next(r for r in visits if r["trial"] == "ZONE" and r["months"] == "12")
    observed_ratio = float(zone["zoledronic_acid_pct"]) / float(zone["placebo_pct"])
    table(
        ROOT / "historical_distances.csv",
        ["frozen_target_method", "estimate", "absolute_distance_to_ZONE_12m_ratio"],
        [
            (name, f"{v:.6f}", f"{abs(v - observed_ratio):.6f}")
            for name, v in frozen.items()
        ],
        args.write,
    )

    refits = read(ROOT / "refits.csv")
    locked = {
        r["method"]: float(r["risk_ratio"])
        for r in read(ROOT / "imaging_sensitivity.csv")
    }
    keys = [(r["variant"], int(r["seed"])) for r in refits]
    if sorted(keys) != [(v, s) for v in ("challenger", "primary") for s in (22, 251)]:
        raise ValueError("Expected the two original settings and two seeds")
    if any((r["updates"], r["release"]) != ("3000", "0.16.2") for r in refits):
        raise ValueError("Unexpected update count or ParticleGAN version")
    if len({r["development_sha256"] for r in refits}) != 1:
        raise ValueError("The sensitivity fits used different training data")
    for variant in ("primary", "challenger"):
        logs = [
            float(r["BP_log_risk_ratio"]) for r in refits if r["variant"] == variant
        ]
        estimate = math.exp(sum(logs) / len(logs))
        if not math.isclose(estimate, locked[variant], abs_tol=1e-8):
            raise ValueError(f"{variant} ensemble differs from its member forecasts")
    table(
        ROOT / "endpoint_effect.csv",
        [
            "method",
            "original_risk_ratio",
            "imaging_row_risk_ratio",
            "change_in_ratio",
            "absolute_distance_to_ZONE_12m_ratio",
        ],
        [
            (
                method,
                f"{frozen[method]:.6f}",
                f"{v:.6f}",
                f"{v - frozen[method]:.6f}",
                f"{abs(v - observed_ratio):.6f}",
            )
            for method, v in locked.items()
        ],
        args.write,
    )


if __name__ == "__main__":
    main()
