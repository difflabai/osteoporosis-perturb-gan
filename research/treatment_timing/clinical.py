"""Calculate additional clinical endpoints from their reported trial data."""

import json
import sys

from forecast import ROOT, design, read

sys.path.insert(0, str(ROOT.parent / "local_risk"))
from calibrate import observed_effect


def direct():
    _, arms, _ = design()
    groups = {}
    for row in read("clinical_counts.csv"):
        groups.setdefault(row["outcome"], {})[row["arm"]] = (
            int(row["events"]),
            int(row["total"]),
        )
    return {
        key: observed_effect(*values[arms[0]], *values[arms[1]])
        for key, values in groups.items()
    }


def save(result):
    (ROOT / "clinical.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


def main():
    from math import exp, log, sqrt
    from statistics import NormalDist
    from forecast import risk_over_time

    _, arms, source = design()
    exposure_sensitivity = {}
    registry = {
        r["arm"]: int(r["events"]) / int(r["total"])
        for r in read("clinical_counts.csv")
        if r["outcome"].startswith("Z-FAST registry")
    }
    for arm in arms:
        k, n = source[arm]
        exposure_sensitivity[arm] = dict(
            paper_empirical_60=risk_over_time(k / n, 60 / 36),
            paper_empirical_61=risk_over_time(k / n, 61 / 36),
            registry_empirical_60=risk_over_time(registry[arm], 60 / 36),
        )
    target = {
        (r["setting"], r["arm"]): (int(r["events"]), int(r["total"]))
        for r in read("evaluation.csv")
    }
    contributions = []
    for site in ("Z-FAST final", "N03CC"):
        a, n = target[site, arms[0]]
        c, m = target[site, arms[1]]
        variance = 1 / a - 1 / n + 1 / c - 1 / m
        contributions.append((log((a / n) / (c / m)), 1 / variance))
    weights = sum(w for v, w in contributions)
    estimate = sum(v * w for v, w in contributions) / weights
    half = NormalDist().inv_cdf(0.975) / sqrt(weights)
    save(
        dict(
            clinical_differences=direct(),
            empirical_source_sensitivity=exposure_sensitivity,
            common_five_year_risk_ratio=dict(
                estimate=exp(estimate),
                lower95=exp(estimate - half),
                upper95=exp(estimate + half),
            ),
        )
    )


if __name__ == "__main__":
    main()
