"""Freeze stage risks before opening the external calcium outcomes."""

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from data import OUTCOMES, STAGES, development, inputs, save
from fit import archive, load_formulation, restore_draws
from sklearn.isotonic import IsotonicRegression


def risks(table):
    return np.column_stack(
        [table[:, g:].sum(axis=1) / table.sum(axis=1) for g in OUTCOMES.values()]
    )


def forecast(cache, write):
    torch.set_num_threads(1)
    obs = development(cache)
    raw, ids, digest = inputs(obs)
    total = obs.sum()
    ns = obs.sum(axis=1)
    overall = obs.sum(axis=0) / total
    empirical = risks(obs)
    stage = np.arange(5)
    monotone = np.column_stack(
        [
            IsotonicRegression().fit_transform(stage, col, sample_weight=ns)
            for col in empirical.T
        ]
    )
    predictions = {
        "same_stage": empirical,
        "shrink_20": risks(obs + 20 * overall),
        "monotone": monotone,
        "overall": risks(np.tile(overall, (5, 1))),
    }
    spec = load_formulation()
    counts = []
    for variant in spec["variants"]:
        steps = defaultdict(list)
        for seed in spec["seeds"]:
            with np.load(archive(variant, seed)) as a:
                assert a["input_sha256"].item() == digest
                np.testing.assert_array_equal(a["train_ids"], ids)
                np.testing.assert_array_equal(a["mean"], raw.mean(0))
                np.testing.assert_array_equal(a["sd"], raw.std(0))
                old, fresh = restore_draws(a, spec, variant, seed)
                for step, sample in [
                    (750, a["draws_750"]),
                    (1500, a["draws_1500"]),
                    (3000, old),
                    ("fresh", fresh),
                ]:
                    cat = np.rint(sample.astype(float) * a["sd"] + a["mean"]).astype(
                        int
                    )
                    stage_idx, grade_idx = np.clip(cat, [0, 0], [4, 3]).T
                    synth = np.bincount(
                        4 * stage_idx + grade_idx, minlength=20
                    ).reshape(5, 4)
                    assert synth.sum() == len(sample)
                    # Same total count as the original population before smoothing.
                    mix = 0.5 * (obs + total * synth / len(sample))
                    steps[step].append(risks(mix + 0.5))
                    for (i, j), count in np.ndenumerate(synth):
                        counts.append((variant, seed, step, STAGES[i], j, count))
        for step, values in steps.items():
            predictions[f"{variant}_{step}"] = np.mean(values, axis=0)
    rows = []
    for method, values in predictions.items():
        combined = np.average(values[:3], weights=ns[:3], axis=0)
        for i, v in enumerate(np.vstack([values, combined])):
            for j, (k, prob) in enumerate(zip(OUTCOMES, v, strict=True)):
                low, high = (
                    (values[:3, j].min(), values[:3, j].max())
                    if i == 5
                    else (prob, prob)
                )
                rows.append((method, STAGES[i], k, prob, low, high))
    save(
        "forecasts.csv",
        pd.DataFrame(
            rows, columns=["method", "stage", "outcome", "risk", "mix_min", "mix_max"]
        ),
        write,
    )
    save(
        "draw_counts.csv",
        pd.DataFrame(
            counts, columns=["variant", "seed", "step", "stage", "grade", "draws"]
        ),
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)
