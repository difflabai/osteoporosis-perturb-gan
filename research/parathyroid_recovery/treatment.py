"""Calculate absolute differences from the reported randomized clinical events."""

import argparse

import numpy as np
import pandas as pd
from cohort import table
from scipy.stats import binomtest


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
