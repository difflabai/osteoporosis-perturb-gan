"""Predict repeat-fracture risk without accessing near-threshold follow-up."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import FEATURES, baseline, table, training
from fit import archive, load_formulation, restore_draws
from scipy.spatial import cKDTree
from sklearn.linear_model import LogisticRegression


def predict(cache, write):
    torch.set_num_threads(1)
    spec = load_formulation()
    held = baseline(cache).query("held")
    raw, ids, digest, y, w = training(cache)
    assert not np.intersect1d(held.index, ids).size
    x = raw[:, :-1]
    mean = x.mean(0)
    sd = x.std(0)
    design = (x - mean) / sd
    z = (held[FEATURES].to_numpy() - mean) / sd
    report = held[["score", "eligible", "recommend"]].copy()
    report["incidence"] = np.mean(y * w)
    for name, ind in [("age_logistic", [0]), ("logistic", list(range(len(FEATURES))))]:
        estimator = LogisticRegression(C=1, max_iter=1000).fit(
            design[:, ind], y, sample_weight=w
        )
        report[name] = estimator.predict_proba(z[:, ind])[:, 1]
    support = []
    for variant in spec["variants"]:
        samples = {}
        for seed in spec["seeds"]:
            with np.load(archive(variant, seed)) as a:
                assert a["input_sha256"].item() == digest
                np.testing.assert_array_equal(ids, a["train_ids"])
                np.testing.assert_array_equal(a["mean"], raw.mean(0))
                final, fresh = restore_draws(a, spec, variant, seed)
                for step, points in [
                    (750, a["draws_750"]),
                    (1500, a["draws_1500"]),
                    (3000, final),
                    ("fresh", fresh),
                ]:
                    coords = points[:, :-1].astype(float)
                    _, near = cKDTree(coords).query(z, k=128)
                    target = points[:, -1].astype(float) * a["sd"][-1] + a["mean"][-1]
                    estimate = target[near].mean(axis=1)
                    samples.setdefault(step, []).append(estimate)
                    inside = (
                        (z >= coords.min(axis=0)) & (z <= coords.max(axis=0))
                    ).all(axis=1)
                    support.append(
                        {
                            "variant": variant,
                            "seed": seed,
                            "step": step,
                            "n": len(z),
                            "inside_generated": int(inside.sum()),
                            "min_unclipped": float(estimate.min()),
                            "max_unclipped": float(estimate.max()),
                        }
                    )
        for step, arr in samples.items():
            report[f"{variant}_{step}"] = np.clip(np.mean(arr, axis=0), 0, 1)
    table("forecasts.csv", report.reset_index(), write)
    table("support.csv", pd.DataFrame(support), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    predict(a.cache, a.write)
