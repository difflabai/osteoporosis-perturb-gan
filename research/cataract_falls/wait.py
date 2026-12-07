"""Estimate fall events over a shorter cataract wait using trial rate ratios."""

import argparse
import json
import math

RATIOS = {"first": (0.66, 0.45, 0.96), "second": (0.68, 0.39, 1.19)}


def estimate(eye, patients, days_earlier, baseline_rate):
    if (
        not isinstance(patients, int)
        or patients < 1
        or not 0 <= days_earlier <= 365.25
        or not math.isfinite(baseline_rate)
        or baseline_rate < 0
    ):
        raise ValueError(
            "Use a positive whole patient count, 0–365.25 days earlier and a finite nonnegative observed rate."
        )
    expected = patients * days_earlier / 365.25 * baseline_rate
    ratio, low, high = RATIOS[eye]
    return {
        "eye": eye,
        "patients": patients,
        "days_earlier": days_earlier,
        "baseline_falls_per_person_year": baseline_rate,
        "expected_falls_while_waiting": expected,
        "falls_averted_point": expected * (1 - ratio),
        "falls_averted_range_from_trial_ratio": [
            expected * (1 - high),
            expected * (1 - low),
        ],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("eye", choices=RATIOS)
    p.add_argument("--patients", type=int, required=True)
    p.add_argument("--days-earlier", type=float, required=True)
    p.add_argument(
        "--baseline-rate",
        type=float,
        required=True,
        help="Locally observed falls per person-year while waiting for this eye",
    )
    args = p.parse_args()
    try:
        result = estimate(**vars(args))
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(result, indent=2, allow_nan=False))
