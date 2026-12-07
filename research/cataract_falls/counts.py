"""Audit what the FOCUS margins allow for the distribution of falls."""

import argparse
import itertools
import json
import math

import numpy as np
from forecast import ROOT, archive
from scipy.optimize import Bounds, LinearConstraint, milp


def limits(n, fallers, maximum, mean, sd):
    # Integer histograms of positive fall counts. The zero cell is published.
    k = np.arange(1, maximum + 1)
    lower = np.zeros(maximum)
    lower[-1] = 1
    bounds = Bounds(lower, np.full(maximum, fallers))
    by_cut = {2: [], 3: []}
    for total in range(math.ceil((mean - 0.005) * n), math.ceil((mean + 0.005) * n)):
        sslo = math.ceil((sd - 0.005) ** 2 * (n - 1) + total**2 / n)
        sshi = math.ceil((sd + 0.005) ** 2 * (n - 1) + total**2 / n) - 1
        cons = LinearConstraint(
            np.vstack([np.ones(maximum), k, k * k]),
            [fallers, total, sslo],
            [fallers, total, sshi],
        )
        for cut, solutions in by_cut.items():
            goal = (k >= cut).astype(float)
            for sign in [1, -1]:
                result = milp(
                    sign * goal,
                    integrality=np.ones(maximum),
                    bounds=bounds,
                    constraints=cons,
                    options={"mip_rel_gap": 0},
                )
                if result.status == 2:
                    continue
                if not result.success:
                    raise ValueError(result.message)
                hist = np.rint(result.x).astype(int)
                assert (
                    hist.sum() == fallers
                    and hist @ k == total
                    and sslo <= hist @ (k * k) <= sshi
                    and hist[-1] >= 1
                )
                solutions.append(int(hist @ goal))
    return {str(c): [min(v), max(v)] for c, v in by_cut.items()}


def exhaustive(n, fallers, maximum, mean, sd, ddof):
    assert maximum == 4
    out = []
    for b, c, d in itertools.product(
        range(fallers + 1), range(fallers + 1), range(1, fallers + 1)
    ):
        a = fallers - b - c - d
        if a < 0:
            continue
        counts = np.array([n - fallers, a, b, c, d])
        total = counts @ np.arange(5)
        obs_sd = np.sqrt((counts @ (np.arange(5) ** 2) - total**2 / n) / (n - ddof))
        if round(total / n, 2) == mean and round(obs_sd, 2) == sd:
            out.append(counts.tolist())
    return sorted(out)


def audit():
    cohort = json.loads((ROOT / "cohort.json").read_text())
    ranges = []
    for i, (n, fallers, k, (m, s)) in enumerate(
        zip(
            cohort["participants"],
            cohort["fallers"],
            cohort["maximum"],
            cohort["mean_sd"],
            strict=True,
        )
    ):
        bounds = limits(n, fallers, k, m, s)
        record = {
            "n": n,
            "positive": fallers,
            "range_number_with_at_least": bounds,
            "labeled_more_than_two": cohort["reported_more_than_two"][i],
        }
        if k == 4:
            record["histograms_sample_sd"] = exhaustive(n, fallers, k, m, s, 1)
            record["histograms_population_sd"] = exhaustive(n, fallers, k, m, s, 0)
        ranges.append(record)
    return ranges


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    archive("count_bounds.json", audit(), a.write)
