"""Calculate absolute differences from the reported randomized clinical events."""

import argparse

import numpy as np
import pandas as pd
from cohort import table
from scipy.stats import binomtest, t


def difference(a, n, b, m):
    p, q = a / n, b / m
    l1, u1 = binomtest(a, n).proportion_ci(method="wilson")
    l0, u0 = binomtest(b, m).proportion_ci(method="wilson")
    return p - q, p - q - np.hypot(p - l1, u0 - q), p - q + np.hypot(u1 - p, q - l0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    endpoints = [
        (
            "zoledronate",
            "hbs_after_curative_surgery",
            6,
            22,
            6,
            23,
            "10.1016/j.eprac.2026.07.020",
        ),
        (
            "zoledronate",
            "any_adverse_event",
            21,
            24,
            12,
            24,
            "10.1016/j.eprac.2026.07.020",
        ),
        ("zoledronate", "paresthesias", 10, 24, 3, 24, "10.1016/j.eprac.2026.07.020"),
        (
            "calcitriol",
            "symptomatic_hypocalcemia",
            11,
            40,
            28,
            40,
            "10.1007/s40618-022-01963-8",
        ),
        (
            "parathyroidectomy",
            "new_fracture_ten_year_cohort",
            18,
            64,
            21,
            64,
            "10.1002/jbmr.4763",
        ),
    ]
    rows = []
    for treatment, endpoint, a, n, b, m, doi in endpoints:
        point, lo, hi = difference(a, n, b, m)
        rows.append(
            {
                "treatment": treatment,
                "endpoint": endpoint,
                "active_events": a,
                "active_n": n,
                "comparator_events": b,
                "comparator_n": m,
                "difference": point,
                "lo": lo,
                "hi": hi,
                "source_doi": doi,
            }
        )
    table(pd.DataFrame(rows), "treatment.csv", args.write)
    a, n, b, m = endpoints[0][2:6]
    rows = [
        {
            "assigned_za_cases": a + i,
            "assigned_placebo_cases": b + j,
            "difference": (a + i - b - j) / 24,
        }
        for i in range(24 - n + 1)
        for j in range(24 - m + 1)
    ]
    table(pd.DataFrame(rows), "randomized_bounds.csv", args.write)

    means = []
    for endpoint, active, sd1, control, sd0 in [
        ("calcium_48h_mg_dl", 8.57, 0.30, 8.33, 0.38),
        ("hospital_days", 1.26, 0.45, 1.77, 0.62),
    ]:
        variance = np.array([sd1**2 / 40, sd0**2 / 40])
        df = variance.sum() ** 2 / (variance**2 / 39).sum()
        margin = t.ppf(0.975, df) * np.sqrt(variance.sum())
        point = active - control
        means.append(
            {
                "endpoint": endpoint,
                "active_n": 40,
                "control_n": 40,
                "active_mean": active,
                "active_sd": sd1,
                "control_mean": control,
                "control_sd": sd0,
                "difference": point,
                "lo": point - margin,
                "hi": point + margin,
            }
        )
    table(pd.DataFrame(means), "calcitriol.csv", args.write)
