"""Distinguish people with fractures, repeat vertebral fractures, and clinical events."""

import json

import pandas as pd
from outcomes import ROOT, difference


def main():
    data = pd.read_csv(ROOT / "fractures.csv").set_index(["cohort", "arm"])
    results = []
    for cohort in (0, 1):
        frame = (
            pd.read_csv(ROOT / f"cohort{cohort}.csv")
            .set_index("arm")
            .join(data.loc[cohort], validate="one_to_one")
        )
        extra = frame.total_new_vertebral - frame.events
        if (extra < frame.people_with_multiple).any() or (
            frame.events < frame.people_with_multiple
        ).any():
            raise ValueError("Incompatible vertebral fracture totals")
        multiple = frame.people_with_multiple
        clinical = frame.people_with_any_clinical_fracture
        # Counts per person with a follow-up film; positive values indicate fewer fractures on treatment.
        summary = {}
        for name, series in [
            ("first", frame.events),
            ("beyond_first", extra),
            ("all", frame.total_new_vertebral),
        ]:
            rates = series / frame.analyzed
            summary[name] = 100 * (rates.comparator - rates.active)
        results.append(
            {
                "cohort": cohort,
                "vertebral_fractures_averted_per_100_with_films": summary,
                "multiple_vertebral_risk_difference_and_95ci": difference(
                    multiple.active,
                    frame.analyzed.active,
                    multiple.comparator,
                    frame.analyzed.comparator,
                ),
                "any_clinical_risk_difference_and_95ci": difference(
                    clinical.active,
                    frame.randomized.active,
                    clinical.comparator,
                    frame.randomized.comparator,
                ),
            }
        )
    (ROOT / "details.json").write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
