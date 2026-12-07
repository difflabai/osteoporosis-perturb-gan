"""Bound the restricted time to a first positive scheduled assessment."""

import argparse
from itertools import product

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from study import load, record


def solve(weeks, counts, n, monotone):
    # Each history specifies underlying status and whether each reading was
    # available. Intervals end at the next scheduled visit or the week-eight cap.
    histories = []
    for truth in product(range(2), repeat=4):
        if monotone and sorted(truth) != list(truth):
            continue
        for observed in product(range(2), repeat=4):
            reported = tuple(
                (v if obs else -1) for v, obs in zip(truth, observed, strict=True)
            )
            histories.append((truth, reported))
    truth, reported = map(np.array, zip(*histories, strict=True))
    totals = [n]
    constraints = [np.ones(len(histories))]
    for i, (positive, assessed) in enumerate(counts):
        totals.extend([positive, assessed - positive])
        constraints.extend([reported[:, i] == 1, reported[:, i] == 0])
    A = np.array(constraints)

    def extremes(values):
        possible = []
        for direction in [1, -1]:
            fit = milp(
                direction * values,
                integrality=np.ones(len(histories)),
                bounds=Bounds(0, n),
                constraints=LinearConstraint(A, totals, totals),
            )
            if not fit.success:
                raise ValueError(fit.message)
            witness = np.rint(fit.x).astype(int)
            if (witness < 0).any() or not np.array_equal(A @ witness, totals):
                raise ValueError("Integer witness violates a visit total")
            possible.append(int(values @ witness))
        return possible

    results = {}
    for name, assess in [
        ("complete_ascertainment", truth),
        ("recorded_positive_required", reported),
    ]:
        never_yet = np.cumprod(assess[:, :3] != 1, axis=1)
        wait = never_yet @ np.diff(weeks)
        aggregate = extremes(wait)
        results[name] = {
            "total_extra_person_weeks": aggregate,
            "mean_extra_weeks": [v / n for v in aggregate],
            "still_waiting_after_week_six": extremes(never_yet[:, -1]),
        }
    return results


def waiting():
    outcomes = load("outcomes.json")
    weeks = [2, 4, 6, 8]
    n = outcomes["randomized"]["placebo"]
    counts = [
        [v["placebo"]["union"], v["placebo"]["assessed"]]
        for v in (outcomes["visits"][str(w)] for w in weeks)
    ]
    return {
        label: solve(weeks, counts, n, mono)
        for label, mono in [
            ("monotone_union", True),
            ("allow_reading_reversals", False),
        ]
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record("waiting.json", waiting(), p.parse_args().write)
