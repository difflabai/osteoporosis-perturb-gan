"""Sensitivity of frozen offers to the control grade totals printed in Figure 3."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, baseline, outcomes, table
from score import PRIMARY, difference

FIGURE = {1: np.array([5, 9, 11, 5]), 2: np.array([24, 4, 2, 0])}


def extremes(coefficients, count):
    vals = np.sort(coefficients)
    return np.array([vals[:count].sum(), vals[-count:].sum()])


def sensitivity(cache, write):
    d = outcomes(cache, baseline(cache), ["PainPosit"])
    actual = {
        arm: np.bincount(g.PainPosit.to_numpy(int), minlength=5)[1:]
        for arm, g in d.groupby("Group")
    }
    assert np.array_equal(actual[2], FIGURE[2]) and np.array_equal(
        actual[1] - FIGURE[1], [-4, 9, -1, -4]
    )
    grades = []
    for source, counts in [("participant_file", actual), ("figure_3", FIGURE)]:
        for arm, values in counts.items():
            grades.append((source, int(arm), *values, values[:2].sum()))
    table(
        "source_grades.csv",
        pd.DataFrame(
            grades,
            columns=[
                "source",
                "arm",
                "grade1",
                "grade2",
                "grade3",
                "grade4",
                "successes",
            ],
        ),
        write,
    )
    contrasts = []
    for source, counts in [("participant_file", actual), ("figure_3", FIGURE)]:
        contrasts.append(
            (source, *difference(counts[2][:2].sum(), 30, counts[1][:2].sum(), 30))
        )
    table(
        "source_contrasts.csv",
        pd.DataFrame(contrasts, columns=["source", "risk_difference", "low", "high"]),
        write,
    )
    held = d[d.held]
    offers = pd.read_csv(HERE / "offers.csv").pivot(
        index="person", columns="rule", values="half"
    )
    results = pd.read_csv(HERE / "comparisons.csv")
    controls = d[d.Group == 1]
    y = (controls.PainPosit <= 2).astype(int).to_numpy()
    rows = []
    for name in ["random", "baseline_pain", "logistic"]:
        # Each control success adds this coefficient to the adjusted difference.
        # Development outcomes have zero coefficient with the fitted offers fixed.
        c = (
            (-2 * (offers[PRIMARY] - offers[name]) / len(held))
            .reindex(controls.index, fill_value=0)
            .to_numpy()
        )
        original = results.loc[
            results.comparator == name + "_half", "difference"
        ].item()
        minimal = original + extremes(-c[controls.PainPosit == 2], 5)
        any_assignment = original - c @ y + extremes(c, 14)
        rows.append((name, original, *minimal, *any_assignment))
    table(
        "sensitivity.csv",
        pd.DataFrame(
            rows,
            columns=[
                "comparator",
                "file_difference",
                "minimal_edits_low",
                "minimal_edits_high",
                "any_control_assignment_low",
                "any_control_assignment_high",
            ],
        ),
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    sensitivity(a.cache, a.write)
