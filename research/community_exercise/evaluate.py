"""Evaluate cumulative-probability scores on participant counts."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def cutoffs(probabilities):
    return np.array([sum(probabilities[1:]), sum(probabilities[2:])])


def errors(p, counts):
    n = counts.sum(axis=1)
    cases = np.array([cutoffs(row) for row in counts])
    loss = (cases * (1 - p) ** 2 + (n[:, None] - cases) * p**2).sum() / (2 * n.sum())
    observed = cases / n[:, None]
    advantage = 100 * (p[1] - p[0])
    difference_error = abs(advantage[1] - 100 * (observed[1, 1] - observed[0, 1]))
    return {
        "ranked_probability_score": float(loss),
        "recurrent_difference_error_per_100": float(difference_error),
        "fewer_per_100": advantage.tolist(),
        "reaches_five_per_100": bool(advantage[1] >= 5),
    }


def anchored(p, local):
    # At each threshold transfer treatment/control odds to the observed control.
    a, b = p
    num = a * (1 - b) * local
    den = num + (1 - a) * b * (1 - local)
    if not (den > 0).all():
        return None
    treat = num / den
    if treat[1] > treat[0]:
        return None
    return np.stack([treat, local])


def missing_bounds():
    with (ROOT / "development.csv").open() as f:
        rows = list(csv.DictReader(f))
    bounds = []
    for cols in (("one", "two", "three_plus"), ("two", "three_plus")):
        risks = []
        for row in rows:
            n = int(row["randomized"])
            missing = n - int(row["assessed"])
            y = sum(int(row[k]) for k in cols)
            risks.append([y / n, (y + missing) / n])
        t, c = risks
        bounds.append([100 * (c[0] - t[1]), 100 * (c[1] - t[0])])
    return bounds


def evaluate():
    forecast = json.loads((ROOT / "forecasts.json").read_text())
    target = json.loads((ROOT / "trials.json").read_text())["oregon"]
    counts = np.array([target[arm]["fall_counts"] for arm in forecast["arms"]])
    control = cutoffs(counts[1]) / sum(counts[1])
    models = {}
    for name, raw in forecast["probabilities"].items():
        p = np.array([cutoffs(row) for row in raw])
        conditional = anchored(p, control)
        mixed = p.mean(axis=0)
        mme = np.array(target["multimodal"]["fall_counts"])
        models[name] = {
            "source_only": errors(p, counts),
            "with_local_control": errors(conditional, counts)
            if conditional is not None
            else None,
            "multimodal_predicted_risk": mixed.tolist(),
            "multimodal_observed_risk": (cutoffs(mme) / mme.sum()).tolist(),
        }
    metrics = ["ranked_probability_score", "recurrent_difference_error_per_100"]
    passes = [
        model
        for model in ("primary", "challenger")
        if all(
            models[model]["source_only"][metric]
            < models[baseline]["source_only"][metric]
            for baseline in ("pooled", "observed", "half_shrinkage")
            for metric in metrics
        )
    ]
    return {
        "source_missing_benefit_bounds_per_100": missing_bounds(),
        "models": models,
        "models_passing": passes,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    path = ROOT / "evaluation.json"
    output = json.dumps(evaluate(), indent=2, allow_nan=False) + "\n"
    if parser.parse_args().write:
        path.write_text(output)
    else:
        assert path.read_text() == output
