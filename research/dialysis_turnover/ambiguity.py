"""Bound frozen review yields under the smallest changes matching supplement Table S4."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, baseline, outcomes, source, table

# Counts in the authors' published supplement, in low, normal, high biopsy order.
PUBLISHED = {"low": [22, 2, 4], "middle": [9, 1, 10], "high": [2, 0, 26]}


def check(d, write):
    matrix = pd.crosstab(d.stratum, d.turnover)
    summary = []
    for key, values in PUBLISHED.items():
        for code, count in enumerate(values):
            summary.append([key, code, matrix.loc[key, code], count])
    table(
        pd.DataFrame(
            summary,
            columns=["pth_stratum", "turnover_code", "workbook", "supplement_S4"],
        ),
        "source_comparison.csv",
        write,
    )
    # Preserve normal labels and reassign the fewest patients possible. Review
    # weights stay frozen and equal zero for anyone outside the held decision.
    removals = d.stratum.eq("low") & d.turnover.eq(0)
    additions = d.stratum.eq("high") & d.turnover.eq(2)
    nr = int(matrix.loc["low", 0] - PUBLISHED["low"][0])
    na = int(PUBLISHED["high"][0] - matrix.loc["high", 0])
    assert nr == na == 2 and matrix.loc["middle"].tolist() == PUBLISHED["middle"]

    def limits(weight):
        values = weight.reindex(d.index, fill_value=0)
        as_printed = values @ d.low_turnover
        r, a = np.sort(-values[removals]), np.sort(values[additions])
        return [
            as_printed,
            as_printed + r[:nr].sum() + a[:na].sum(),
            as_printed + r[-nr:].sum() + a[-na:].sum(),
        ]

    rows = []
    reviews = pd.read_csv(HERE / "reviews.csv")
    for label, g in reviews.groupby("group"):
        w = g.pivot(index="id", columns="method", values="review")
        for name in [
            "primary_3000",
            "logistic",
            "lowest_ap",
            "lowest_pth",
            "stratum",
            "incidence",
        ]:
            rows.append([label, name, "cases_found", *limits(w[name])])
            rows.append(
                [label, name, "primary_extra", *limits(w.primary_3000 - w[name])]
            )
        rows.append(
            [label, "eligible", "cases_present", *limits(pd.Series(1.0, index=w.index))]
        )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "group",
                "method",
                "measure",
                "workbook",
                "possible_min",
                "possible_max",
            ],
        ),
        "label_bounds.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = source(args.cache)
    check(outcomes(path, baseline(path)).set_index("id"), args.write)
