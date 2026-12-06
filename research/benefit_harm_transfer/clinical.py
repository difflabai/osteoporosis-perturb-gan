"""Calculate absolute outcome differences for the additional randomized comparisons."""

import csv
import json
from pathlib import Path

from compare import difference

ROOT = Path(__file__).resolve().parent


def main():
    with (ROOT / "clinical_inputs.csv").open() as stream:
        records = list(csv.DictReader(stream))
    results = []
    for r in records:
        e, n, f, m = [
            int(r[k])
            for k in ("active_events", "active_n", "comparator_events", "comparator_n")
        ]
        if not (0 <= e <= n and 0 <= f <= m and n * m > 0):
            raise ValueError("Invalid endpoint count")
        point, low, high = difference(e, n, f, m)
        results.append(
            dict(
                comparison=r["comparison"],
                endpoint=r["endpoint"],
                active_minus_comparator_per_1000=point * 1000,
                lower95_per_1000=low * 1000,
                upper95_per_1000=high * 1000,
            )
        )
    # This score compares marginal event frequencies on an illustrative scale.
    # Bonferroni limits include both risk differences without assuming independence.
    target = json.loads((ROOT / "confirmation.json").read_text())
    f, fl, fu = difference(
        target["comparator_efficacy"],
        target["comparator_efficacy_n"],
        target["active_efficacy"],
        target["active_efficacy_n"],
        alpha=0.025,
    )
    h, hl, hu = difference(
        target["active_harm_events"],
        target["active_harm_n"],
        target["comparator_harm_events"],
        target["comparator_harm_n"],
        alpha=0.025,
    )
    for weight in (0, 1, 2, 3):
        results.append(
            dict(
                fracture_units_per_MACE=weight,
                net_per_1000=1000 * (f - weight * h),
                simultaneous_lower_per_1000=1000 * (fl - weight * hu),
                simultaneous_upper_per_1000=1000 * (fu - weight * hl),
            )
        )
    results.append(dict(point_break_even_fracture_units_per_MACE=f / h))
    (ROOT / "clinical_results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
