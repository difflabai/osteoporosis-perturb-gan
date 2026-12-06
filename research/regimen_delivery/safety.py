"""Describe measured two-year tolerability and equal-trial absolute risk differences."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent))
from dose_retention.evaluate import mover


def main():
    data = pd.read_csv(ROOT / "safety.csv")
    results = []
    for outcome, group in data.groupby("outcome", sort=False):
        if len(group) != 2 or not group.study.is_unique:
            raise ValueError("Expected the two independent studies")
        for label, rows in [
            *group.groupby("study", sort=False),
            ("equal trial average", group),
        ]:
            y = rows[["simpler_events", "reference_events"]].to_numpy().ravel()
            n = rows[["simpler_total", "reference_total"]].to_numpy().ravel()
            risk = y / n
            weights = np.tile([1.0, -1.0], len(rows)) / len(rows)
            limits = np.array(
                [
                    binomtest(int(a), int(b)).proportion_ci(method="wilson")
                    for a, b in zip(y, n)
                ]
            )
            low, high = mover(weights, risk, limits)
            results.append(
                {
                    "study": label,
                    "outcome": outcome,
                    "difference": weights @ risk,
                    "lower95": low,
                    "upper95": high,
                }
            )
    pd.DataFrame(results).to_csv(
        ROOT / "safety_effects.csv", index=False, float_format="%.15g"
    )


if __name__ == "__main__":
    main()
