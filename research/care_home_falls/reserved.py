"""Exploratory resource tradeoff after scoring the frozen primary comparison."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import csv_file
from forecast import BASE, PRIMARY
from score import read, select


def explore(cache):
    data, pred = read(cache)
    rows = []
    for year, ids in data.groupby("YEAR_T").groups.items():
        g = data.loc[ids]
        no_recent = g.FALL_COUNT_T.to_numpy() == 0
        y = g.FALL_COUNT_NEXT_YEAR.to_numpy()
        n = len(g)
        k = n // 4
        for method in [*BASE, PRIMARY]:
            risk = (
                pred.loc[ids, method].to_numpy() if method != "random" else np.zeros(n)
            )

            def pick(score, k):
                return select(
                    score,
                    np.argsort(-score, kind="stable"),
                    k,
                    np.ones(len(score), dtype=int),
                )

            initial = pick(risk, k)
            for fraction in [0.0, 0.125, 0.25, 0.5]:
                target = int(np.ceil(k * fraction))
                picked = initial.copy()
                if picked[no_recent].sum() < target:
                    picked[no_recent] = pick(risk[no_recent], target)
                    picked[~no_recent] = pick(risk[~no_recent], k - target)
                assert (
                    np.isclose(picked.sum(), k)
                    and picked[no_recent].sum() + 1e-8 >= target
                )
                rows.append(
                    {
                        "year": year,
                        "method": method,
                        "minimum_fraction": fraction,
                        "slots": k,
                        "slots_no_recent": picked[no_recent].sum(),
                        "fall_events": picked @ y,
                        "fallers": picked @ (y > 0),
                        "events_no_recent": picked[no_recent] @ y[no_recent],
                        "fallers_no_recent": picked[no_recent] @ (y[no_recent] > 0),
                    }
                )
    annual = pd.DataFrame(rows)
    return (
        annual.drop(columns="year")
        .groupby(["method", "minimum_fraction"])
        .sum()
        .reset_index()
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(explore(a.cache), "reserved_slots.csv", a.write)
