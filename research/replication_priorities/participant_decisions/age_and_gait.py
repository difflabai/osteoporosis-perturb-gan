"""Exploratory incremental value of gait given age and bone density."""

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, table
from regimen_decisions.evaluate import fmt


def capture(scores, events, sizes, capacity):
    """Expected cases selected at capacity, integrating over ties."""
    total = np.zeros(events.shape[0])
    available = np.full(events.shape[0], capacity)
    for value in sorted(set(scores), reverse=True):
        mask = scores == value
        cases = events[:, mask].sum(axis=1)
        n = sizes[:, mask].sum(axis=1)
        take = np.minimum(available, n)
        total += take * np.divide(cases, n, out=np.zeros(len(n)), where=n > 0)
        available -= take
    return total


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    cells = read(HERE / "cells.csv")
    test = [r for r in cells if r["cohort"] == "evaluation"]
    groups = defaultdict(lambda: np.zeros(2))
    joint = defaultdict(lambda: np.zeros(2))
    for r in cells:
        if r["cohort"] == "development":
            pair = [int(r["events"]), int(r["n"])]
            groups[r["alternative"]] += pair
            joint[r["alternative"], r["profile"]] += pair
    reduced, full = [], []
    for r in test:
        age, profile = r["alternative"], r["profile"]
        e, n = groups[age]
        reduced.append(e / n)
        je, jn = joint[age, profile]
        # Stabilise sparse cells with four observations at the age/BMD-specific rate.
        full.append((je + 4 * e / n) / (jn + 4))
    e = np.array([int(r["events"]) for r in test])
    n = np.array([int(r["n"]) for r in test])
    frequencies = np.concatenate((e, n - e))
    rng = np.random.default_rng(251)
    draws = rng.multinomial(int(n.sum()), frequencies / n.sum(), size=5000)
    sim = np.vstack((frequencies, draws))
    cases, noncases = np.hsplit(sim, 2)
    sizes = cases + noncases
    results = []
    for label, probs in (("age and BMD", reduced), ("age and BMD plus gait", full)):
        probs = np.array(probs)
        captured = capture(probs, cases, sizes, int(n.sum()) // 5)
        brier = (cases * (1 - probs) ** 2 + noncases * probs**2).sum(axis=1) / n.sum()
        results.append((label, captured, brier))
    differences = [b - a for a, b in zip(results[0][1:], results[1][1:], strict=True)]
    label = "plus gait minus age and BMD"
    output = []
    for method, captured, brier in [*results, (label, *differences)]:
        for metric, values in (
            ("expected cases at capacity", captured),
            ("Brier score", brier),
        ):
            output.append(
                [
                    method,
                    metric,
                    fmt(values[0]),
                    *map(fmt, np.quantile(values[1:], [0.025, 0.975])),
                ]
            )
    table(
        HERE / "incremental_gait.csv",
        ["method", "metric", "estimate", "bootstrap_lower95", "bootstrap_upper95"],
        output,
        write,
    )


if __name__ == "__main__":
    main()
