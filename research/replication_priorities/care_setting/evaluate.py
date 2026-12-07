"""Evaluate the one-year clinical fracture forecasts on the combined Japanese and Chinese trials."""

import argparse
import math
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import read, table


def wilson(e, n):
    p, z = e / n, 1.959963984540054
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0, mid - half), min(1, mid + half)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = {
        r["arm"]: (int(r["events"]), int(r["total"]))
        for r in read(ROOT / "observed.csv")
    }
    actual = {a: e / n for a, (e, n) in data.items()}
    pa, pc = actual["active"], actual["comparator"]
    obs_delta = pc - pa
    al, ah = wilson(*data["active"])
    cl, ch = wilson(*data["comparator"])
    lower = obs_delta - math.hypot(pc - cl, ah - pa)
    upper = obs_delta + math.hypot(ch - pc, pa - al)
    intervals = [
        ("active risk", pa, al, ah),
        ("placebo risk", pc, cl, ch),
        ("placebo minus active", obs_delta, lower, upper),
    ]
    table(
        ROOT / "observed_intervals.csv",
        ["quantity", "per_1000", "low95", "high95"],
        [
            [label, *[f"{v * 1000:.5f}" for v in numbers]]
            for label, *numbers in intervals
        ],
        args.write,
    )
    methods = {}
    for r in read(ROOT / "forecasts.csv"):
        methods.setdefault(r["method"], {})[r["arm"]] = float(r["probability"])
    source = read(ROOT / "development.csv")
    methods["direct MORE randomized denominator"] = {
        r["arm"]: int(r["events"]) / int(r["randomized"]) for r in source
    }
    source_rr = methods["direct MORE"]["active"] / methods["direct MORE"]["comparator"]
    methods["observed target placebo x source RR"] = {
        "comparator": pc,
        "active": pc * source_rr,
    }
    scores = []
    for method, p in methods.items():
        loss = mean(
            q * (1 - p[a]) ** 2 + (1 - q) * p[a] ** 2 for a, q in actual.items()
        )
        delta = p["comparator"] - p["active"]
        scores.append(
            [
                method,
                *[
                    f"{1000 * v:.5f}"
                    for v in (
                        p["active"],
                        p["comparator"],
                        delta,
                        abs(delta - obs_delta),
                    )
                ],
                f"{loss:.8f}",
            ]
        )
    table(
        ROOT / "scores.csv",
        [
            "method",
            "active_per_1000",
            "placebo_per_1000",
            "benefit_per_1000",
            "benefit_absolute_error",
            "equal_arm_brier",
        ],
        scores,
        args.write,
    )


if __name__ == "__main__":
    main()
