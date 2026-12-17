"""Repeated clinical comparisons using the prespecified endpoints."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

from analysis_core import Z, average, chosen, read, study, write
from extract import TRIALS, extract, safety
from risk import difference, risk_bounds


def calculate(cache):
    extract(cache)
    risk_bounds(safety(cache))
    chosen("CHEMBL121")
    outcomes = {(r["trial"], r["strength"]): r for r in read("form.csv")}
    percentages = []
    all_effects = []
    summary = []
    for dose in ("2 mg", "8 mg"):
        effects = []
        for t, info in TRIALS.items():
            weeks = info[3]

            def pair(level, trial=t):
                arm = outcomes[trial, level]
                return int(arm["any_fracture"]), int(arm["people"])

            a, n = pair(dose)
            b, m = pair("placebo")
            gap, low, high = difference(a, n, b, m)
            percentages.append(
                {
                    "trial": t,
                    "week": weeks,
                    "strength": dose,
                    "treated_people": a,
                    "treated_n": n,
                    "placebo_people": b,
                    "placebo_n": m,
                    "difference_per_1000": 1000 * gap,
                    "low_per_1000": 1000 * low,
                    "high_per_1000": 1000 * high,
                }
            )
            if not a * b:
                continue
            est = (a / n) / (b / m)
            se = math.sqrt(1 / a - 1 / n + 1 / b - 1 / m)
            row = study(
                t,
                "fracture on form",
                dose,
                est,
                est * math.exp(-Z * se),
                est * math.exp(Z * se),
                "ratio",
                "from form counts",
                se=se,
            )
            if weeks == 48:
                effects.append(row)
        all_effects.extend(effects)
        if len(effects) == 2:
            summary.append(average("fracture on form", effects))
    write("absolute.csv", percentages)
    write("effects.csv", all_effects)
    write("combined.csv", summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    calculate(parser.parse_args().cache)
