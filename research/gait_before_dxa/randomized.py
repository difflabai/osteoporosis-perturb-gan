"""Report observed absolute differences from two distinct randomized decisions."""

import argparse
from math import hypot

import pandas as pd
from cohort_data import store
from scipy.stats import binomtest


def trials(write):
    # SCOOP trial outcome counts, McCloskey et al. Table 1. Reid et al. Table 2.
    rows = []
    reports = [
        (
            "SCOOP",
            "hip fracture",
            "FRAX screening",
            "usual care",
            164,
            6233,
            218,
            6250,
            0.72,
            0.59,
            0.89,
            5,
            "https://doi.org/10.1016/S0140-6736(17)32640-5",
        ),
        (
            "Auckland",
            "any fragility fracture",
            "zoledronate",
            "saline",
            122,
            1000,
            190,
            1000,
            0.63,
            0.50,
            0.79,
            6,
            "https://doi.org/10.1056/NEJMoa1808082",
        ),
        (
            "Auckland",
            "hip fracture",
            "zoledronate",
            "saline",
            8,
            1000,
            12,
            1000,
            0.66,
            0.27,
            1.16,
            6,
            "https://doi.org/10.1056/NEJMoa1808082",
        ),
    ]
    for (
        trial,
        endpoint,
        action,
        control,
        a,
        n,
        b,
        m,
        hr,
        lo,
        hi,
        years,
        source,
    ) in reports:
        x, y = a / n, b / m
        cx = binomtest(a, n).proportion_ci(method="wilson")
        cy = binomtest(b, m).proportion_ci(method="wilson")
        lower = x - y - hypot(x - cx.low, cy.high - y)
        upper = x - y + hypot(cx.high - x, y - cy.low)
        rows.append(
            {
                "trial": trial,
                "outcome": endpoint,
                "years": years,
                "action": action,
                "comparison": control,
                "action_events": a,
                "action_total": n,
                "comparison_events": b,
                "comparison_total": m,
                "crude_change_per_100": 100 * (x - y),
                "score_lower_per_100": 100 * lower,
                "score_upper_per_100": 100 * upper,
                "reported_hazard_ratio": hr,
                "reported_lower": lo,
                "reported_upper": hi,
                "source": source,
            }
        )
    store(pd.DataFrame(rows), "randomized_outcomes.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    trials(p.parse_args().write)
