"""Bound fixed-score differences under the declared subset and label assumptions."""

import argparse
import itertools
import math
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import cohort, table
from evaluate import allocation, inputs
from forecast import PRIMARY


def added_event_bounds(weights, minimum, maximum):
    """Sharp extreme sums over subsets with an admissible number of new events."""
    asc = np.sort(weights)
    lo = np.r_[0, np.cumsum(asc)][minimum : maximum + 1].min()
    hi = np.r_[0, np.cumsum(asc[::-1])][minimum : maximum + 1].max()
    return lo, hi


def bounds(cache, write):
    held, scores = inputs(cache)
    development = cohort(cache, "development", True)
    positive = int(development.event.sum())
    negative = int(development.event.eq(0).sum())
    y = held.event.to_numpy()
    assert len(y) + len(development) == 174 and positive + y.sum() == 69
    primary, baseline = scores[PRIMARY].to_numpy(), scores.bmd_logistic.to_numpy()
    rows = []
    for n in range(3):
        values = []
        for removed in itertools.combinations(range(len(y)), n):
            keep = np.ones(len(y), dtype=bool)
            keep[list(removed)] = False
            k = math.ceil(keep.sum() / 4)
            a, b = allocation(primary[keep], k), allocation(baseline[keep], k)
            diff = a - b
            observed = diff @ y[keep]
            held_neg = diff[y[keep] == 0]
            possible = []
            for train_removed_positive in range(3 - n):
                train_removed_negative = 2 - n - train_removed_positive
                if (
                    train_removed_positive > positive
                    or train_removed_negative > negative
                ):
                    continue
                need = int(93 - (positive - train_removed_positive) - y[keep].sum())
                minimum = max(0, need - (negative - train_removed_negative))
                maximum = min(len(held_neg), need)
                if minimum <= maximum:
                    possible.append(added_event_bounds(held_neg, minimum, maximum))
            values.append(
                [
                    a @ y[keep],
                    b @ y[keep],
                    observed,
                    observed + min(x[0] for x in possible),
                    observed + max(x[1] for x in possible),
                ]
            )
        arr = np.asarray(values)
        rows.append(
            [
                n,
                len(values),
                *arr[:, :3].min(0),
                *arr[:, :3].max(0),
                arr[:, 3].min(),
                arr[:, 4].max(),
            ]
        )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "held_rows_removed",
                "deletion_sets",
                "gan_min",
                "bmd_min",
                "difference_min",
                "gan_max",
                "bmd_max",
                "difference_max",
                "difference_with_missed_labels_min",
                "difference_with_missed_labels_max",
            ],
        ),
        "discrepancy_bounds.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    bounds(a.cache, a.write)
