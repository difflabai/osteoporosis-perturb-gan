"""Compare absolute delirium effects between two independently randomized cohorts."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT = Path(__file__).resolve().parent


def main():
    pilot = json.loads((ROOT / "pilot.json").read_text())
    target = json.loads((ROOT / "confirmation.json").read_text())
    first = [
        pilot[k][field] for k in ("active", "control") for field in ("events", "n")
    ]
    main_endpoint = next(
        row for row in target["contrasts"] if row["endpoint"] == target["primary"]
    )
    effects, variances = [], []
    for active, n, control, m in [first, main_endpoint["events"]]:
        a, c = active / n, control / m
        effects.append(c - a)
        variances.append(a * (1 - a) / n + c * (1 - c) / m)
    change = 100 * (effects[1] - effects[0])
    half = 100 * norm.ppf(0.975) * np.sqrt(sum(variances))
    pd.DataFrame(
        [
            dict(
                pilot_benefit=100 * effects[0],
                later_benefit=100 * effects[1],
                later_minus_pilot=change,
                lower95=change - half,
                upper95=change + half,
            )
        ]
    ).to_csv(ROOT / "sensitivity.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
