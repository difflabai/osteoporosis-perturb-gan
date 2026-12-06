"""Translate the cluster-adjusted Belfast ratio at the control rate over 72 weeks."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    rows = pd.read_csv(ROOT / "events.csv")
    reference = rows.control_rate_per_100 * 10
    for estimate in ["lower95", "ratio", "upper95"]:
        rows["excess_per_1000_at_reference_" + estimate] = reference * (
            rows[estimate] - 1
        )
    rows.to_csv(ROOT / "absolute.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    main()
