"""Quantify vertebral fracture comparisons and audit the additional forest-plot rows."""

import csv
import json
import math
import sys
from statistics import NormalDist
from compare import ROOT, save

sys.path.insert(0, str(ROOT.parent / "local_risk"))
from calibrate import observed_effect


def direct():
    with (ROOT / "fractures.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    for r in rows:
        a, n, b, m = (
            int(r[k])
            for k in ("active_events", "active_n", "control_events", "control_n")
        )
        r.update(
            active="PTHR",
            control="BP",
            contrast=math.log((a / n) / (b / m)),
            **observed_effect(a, n, b, m),
        )
    return rows


if __name__ == "__main__":
    rows = direct()
    save("direct.csv", rows)
    weighted = []
    for row in rows:
        if row["role"] == "primary":
            a, n, b, m = (
                int(row[k])
                for k in ("active_events", "active_n", "control_events", "control_n")
            )
            weighted.append((row["contrast"], 1 / (1 / a - 1 / n + 1 / b - 1 / m)))
    precision = sum(w for _, w in weighted)
    mean = sum(x * w for x, w in weighted) / precision
    half_width = NormalDist().inv_cdf(0.975) / math.sqrt(precision)
    results = {
        "common_effect_crude_rr": [
            math.exp(v) for v in (mean, mean - half_width, mean + half_width)
        ],
        "Hadji_acceptable_radiographs_sensitivity": observed_effect(16, 317, 33, 309),
        "Hadji_AE_discontinuation": observed_effect(35, 360, 28, 350),
        "Hadji_six_month_back_pain_responder_percent": [59, 57],
        "VERO_randomized_per_group": 680,
        "VERO_extra_active_minus_control_unobserved_events_to_equalize_counts": 64 - 28,
        "VERO_missing_imaging_worst_best_rd": [
            (28 - (64 + 680 - 533)) / 680,
            ((28 + 680 - 516) - 64) / 680,
        ],
    }
    (ROOT / "clinical.json").write_text(json.dumps(results, indent=2) + "\n")
