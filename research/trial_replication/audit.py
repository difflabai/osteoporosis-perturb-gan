"""Recalculate the analysis inputs from the published arm counts or estimates."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def verify_estimates(trials):
    a, n = trials.treated_events, trials.treated_n
    b, m = trials.placebo_events, trials.placebo_n
    if not (
        (0 <= a)
        & (a <= n)
        & (0 <= b)
        & (b <= m)
        & (n > 0)
        & (m > 0)
        & ((a > 0) | (b > 0))
    ).all():
        raise ValueError("ineligible counts for a hip-fracture trial")
    correction = np.where((a == 0) | (b == 0), 0.5, 0.0)
    a, n = a + correction, n + 2 * correction
    b, m = b + correction, m + 2 * correction
    np.testing.assert_allclose(trials.effect, -np.log((a / n) / (b / m)))
    np.testing.assert_allclose(trials.se, np.sqrt(1 / a - 1 / n + 1 / b - 1 / m))


def audit():
    anchors = pd.read_csv(ROOT / "anchors.csv")
    confirmations = pd.read_csv(ROOT / "confirmations.csv")
    if set(anchors.drug) != set(confirmations.drug):
        raise ValueError("the drug panels differ")
    trials = pd.concat([anchors, confirmations], ignore_index=True)
    for key in ("trial", "nct"):
        if key in trials and (trials[key].isna().any() or not trials[key].is_unique):
            raise ValueError(f"missing or repeated trial identifier in {key}")
    verify_estimates(anchors)
    verify_estimates(confirmations)


if __name__ == "__main__":
    audit()
