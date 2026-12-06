"""Compare recovery and healing after femoral neck fixation in two pooled trials."""

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "clinical_decision_transfer"))
from clinical import difference


def main():
    result = {}
    # The publication's combined analysis population, 78 teriparatide and 81 placebo.
    with (ROOT / "source_counts.csv").open() as source:
        for row in csv.DictReader(source):
            a, n, b, m = (
                int(row[key])
                for key in (
                    "teriparatide_events",
                    "teriparatide_assessed",
                    "placebo_events",
                    "placebo_assessed",
                )
            )
            if not (0 <= a <= n <= 78 and 0 <= b <= m <= 81):
                raise ValueError("Invalid source counts")
            result[row["endpoint"]] = {
                "assessed_difference_and_95ci": difference(a, n, b, m),
                "unassessed_counts": [78 - n, 81 - m],
                "full_cohort_difference_bounds": [
                    a / 78 - (b + 81 - m) / 81,
                    (a + 78 - n) / 78 - b / 81,
                ],
                "full_cohort_newcombe95_envelope": [
                    difference(a, 78, b + 81 - m, 81)[1],
                    difference(a + 78 - n, 78, b, 81)[2],
                ],
            }
            if row["endpoint"] not in {
                "any_treatment_period_ae",
                "treatment_period_ae_discontinuation",
            }:
                # Figure 1 assigns both untreated participants to placebo.
                result[row["endpoint"]]["all_randomized_difference_bounds"] = [
                    a / 78 - (b + 83 - m) / 83,
                    (a + 78 - n) / 78 - b / 83,
                ]
                result[row["endpoint"]]["all_randomized_newcombe95_envelope"] = [
                    difference(a, 78, b + 83 - m, 83)[1],
                    difference(a + 78 - n, 78, b, 83)[2],
                ]
    (ROOT / "treatment.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
