"""Translate the frozen forecasts to the units used for a treatment decision."""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
METHODS = ["anchor", "no_effect", "gaussian", "empirical", "primary", "challenger"]


def clinical():
    trials = pd.read_csv(ROOT / "scored_trials.csv")
    out = trials[["drug", "trial"]].copy()
    out["follow_up_years"] = trials.follow_up_years
    treated = trials.treated_events / trials.treated_n
    comparator = trials.placebo_events / trials.placebo_n
    out["active_hip_fractures_per_1000"] = treated * 1000
    out["placebo_hip_fractures_per_1000"] = comparator * 1000
    out["observed_hip_fractures_averted_per_1000"] = (comparator - treated) * 1000
    out["observed_crude_risk_ratio"] = np.exp(-trials.effect)
    out["approximate_ratio_lower95"] = np.exp(-trials.effect - 1.96 * trials.se)
    out["approximate_ratio_upper95"] = np.exp(-trials.effect + 1.96 * trials.se)
    for method in METHODS:
        out[method + "_averted_per_1000_at_observed_control_risk"] = (
            1000 * comparator * (-np.expm1(-trials[method]))
        )
    out["source"] = trials.source
    out.to_csv(ROOT / "clinical_effects.csv", index=False, float_format="%.9g")


if __name__ == "__main__":
    clinical()
