"""Evaluate held-trial forecasts, offer policies, and uncertainty in clinical effects."""

import argparse
import itertools
import json
import math

import numpy as np
from data import ROOT, TRIALS, record, trial_data

Z = 1.959963984540054
MODELS = ("overall_arm", "cell_frequency", "no_benefit", "primary", "challenger")


def wilson(n, e):
    p = e / n
    width = Z * math.sqrt(p * (1 - p) / n + Z**2 / (4 * n**2))
    return [(p + Z**2 / (2 * n) + sgn * width) / (1 + Z**2 / n) for sgn in (-1, 1)]


def difference(a, b, ci_a, ci_b):
    d = a - b
    return [
        d - math.hypot(a - ci_a[0], ci_b[1] - b),
        d + math.hypot(ci_a[1] - a, b - ci_b[0]),
    ]


def effects(n, e):
    means = e / n
    bounds = [wilson(total, number) for total, number in zip(n, e)]
    gains = means[::2] - means[1::2]
    intervals = [
        difference(means[i], means[i + 1], bounds[i], bounds[i + 1]) for i in (0, 2)
    ]
    return {
        "benefit": gains.tolist(),
        "intervals": intervals,
        "interaction": float(gains[1] - gains[0]),
        "interaction_interval": difference(
            gains[1], gains[0], intervals[1], intervals[0]
        ),
    }


def forecasts(source):
    n, e, digest = trial_data(source)
    cell = e / n
    arm = e.reshape(2, 2).sum(axis=0) / n.reshape(2, 2).sum(axis=0)
    values = {
        "overall_arm": np.tile(arm, 2),
        "cell_frequency": cell,
        "no_benefit": np.repeat(cell[::2], 2),
    }
    for m in ("primary", "challenger"):
        runs = []
        for seed in (22, 251):
            f = json.loads((ROOT / "fits" / f"{source}-{m}-{seed}.json").read_text())
            if (
                f["source_sha256"],
                f["trial"],
                f["variant"],
                f["seed"],
                f["draws"],
            ) != (digest, source, m, seed, 4096):
                raise ValueError("Incorrect fit provenance")
            runs.append(np.array(f["delirium_draws"]) / 4096)
        values[m] = np.mean(runs, axis=0)
    return values


def policy_score(n, e, p):
    risk = e / n
    weight = n.reshape(2, 2).sum(axis=1) / n.sum()
    gains = p[::2] - p[1::2]
    offer = gains >= 0.10
    standardized = lambda treatment: float(
        weight @ np.where(treatment, risk[1::2], risk[::2])
    )
    return {
        "predictions": p.tolist(),
        "predicted_benefit": gains.tolist(),
        "offer": offer.tolist(),
        "sample": int(n.sum()),
        "brier": float((e @ (1 - p) ** 2 + (n - e) @ p**2) / n.sum()),
        "benefit_mae": float(np.abs(gains - (risk[::2] - risk[1::2])).mean()),
        "fraction_offered": float(weight @ offer),
        "policy_risk": standardized(offer),
        "offer_all_risk": standardized([True, True]),
        "offer_neither_risk": standardized([False, False]),
    }


def missing_range(trial, n, e):
    if trial == "oslo":
        # Dementia status known in everyone. Four usual-care CAM outcomes missing.
        cases = [
            (n + [1, 0, 3, 0], e + [a, 0, b, 0])
            for a, b in itertools.product(range(2), range(4))
        ]
    else:
        # Five treated (zero delirium), seven controls (two delirium) lack dementia classification.
        cases = []
        for control_cases, control_non, treat_non in itertools.product(
            range(3), range(6), range(6)
        ):
            no_control = control_cases + control_non
            cases.append(
                (
                    n + [no_control, treat_non, 7 - no_control, 5 - treat_non],
                    e + [control_cases, 0, 2 - control_cases, 0],
                )
            )
    gains = np.array([(es / ns)[::2] - (es / ns)[1::2] for ns, es in cases])
    return np.stack((gains.min(axis=0), gains.max(axis=0)), axis=1).tolist()


def results():
    trial_effects = {}
    scores = {}
    for target in TRIALS:
        n, e, _ = trial_data(target)
        trial_effects[target] = {
            **effects(n, e),
            "missing_data_benefit_bounds": missing_range(target, n, e),
        }
        predictions = [forecasts(s) for s in TRIALS if s != target]
        scores[target] = {
            m: policy_score(n, e, np.mean([pred[m] for pred in predictions], axis=0))
            for m in MODELS
        }
    summary = {}
    for m in MODELS:
        held = [scores[t][m] for t in TRIALS]
        summary[m] = {
            "pooled_brier": float(
                np.average(
                    [x["brier"] for x in held], weights=[x["sample"] for x in held]
                )
            ),
            "mean_absolute_benefit_error": float(
                np.mean([x["benefit_mae"] for x in held])
            ),
        }
    comparison = all(
        summary["primary"][k] < summary[m][k]
        for k in summary["primary"]
        for m in MODELS[:3]
    )
    policy = True
    for t in TRIALS:
        s = scores[t]["primary"]
        policy &= s["policy_risk"] < min(
            s["offer_all_risk"], s["offer_neither_risk"]
        ) and all(
            flag or gain < 0.1
            for flag, gain in zip(s["offer"], trial_effects[t]["benefit"])
        )
    return {
        "effects": trial_effects,
        "held_trial": scores,
        "summary": summary,
        "selective_access_advances": bool(comparison and policy),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record(ROOT / "results.json", results(), p.parse_args().write)
