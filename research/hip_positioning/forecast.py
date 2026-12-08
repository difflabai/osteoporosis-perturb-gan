"""Predict a tolerable positioning outcome under each randomized treatment."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import ARMS, baseline, feature_values, table, training
from fit import archive, load_formulation, restore_draws
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def slots(score, count):
    score = np.asarray(score)
    edge = np.partition(score, -count)[-count]
    above, tied = score > edge, score == edge
    return above + tied * ((count - above.sum()) / tied.sum())


def generated(a, sample, x):
    query = (x - a["mean"][:2]) / a["sd"][:2]
    coords = sample[:, :2].astype(float)
    grades = sample[:, 2].astype(float) * a["sd"][2] + a["mean"][2]
    return np.array(
        [
            np.average(
                grades < 2.5, weights=slots(-np.square(coords - q).sum(axis=1), 128)
            )
            for q in query
        ]
    )


def forecast(cache, write):
    torch.set_num_threads(1)
    spec = load_formulation()
    d = baseline(cache)
    test = d[d.held]
    data = training(cache)
    by_arm = {}
    for arm in ARMS:
        raw, ids, digest = data[arm]
        x = feature_values(test, d.loc[ids, "Age"].median())
        success = (raw[:, 2] <= 2).astype(int)
        models = {"mean": np.full(len(x), success.mean())}
        if np.unique(success).size == 1:
            models["logistic"] = models["mean"]
        else:
            model = make_pipeline(StandardScaler(), LogisticRegression(C=1)).fit(
                raw[:, :2], success
            )
            models["logistic"] = model.predict_proba(x)[:, 1]
        for variant in spec["variants"]:
            bag = {}
            for seed in spec["seeds"]:
                with np.load(archive(arm, variant, seed)) as a:
                    np.testing.assert_array_equal(a["train_ids"], ids)
                    assert a["input_sha256"].item() == digest
                    old, fresh = restore_draws(a, spec, variant, seed)
                    checkpoints = {str(s): a[f"draws_{s}"] for s in (750, 1500)}
                    checkpoints.update({"3000": old, "fresh": fresh})
                    for step, sample in checkpoints.items():
                        bag.setdefault(step, []).append(generated(a, sample, x))
            models.update(
                {
                    f"{variant}_{s}": np.mean(results, axis=0)
                    for s, results in bag.items()
                }
            )
        by_arm[arm] = models
    forecasts = []
    offers = []
    for method, control in by_arm[1].items():
        peng = by_arm[2][method]
        delta = peng - control
        forecasts.append(
            pd.DataFrame(
                {
                    "person": test.index,
                    "method": method,
                    "p_control": control,
                    "p_peng": peng,
                }
            )
        )
        offers.append(
            pd.DataFrame(
                {
                    "person": test.index,
                    "rule": method,
                    "half": slots(delta, 15),
                    "unlimited": (delta > 0) + 0.5 * (delta == 0),
                }
            )
        )
    for method, score in [
        ("random", np.zeros(len(test))),
        ("baseline_pain", test.VASBasal),
    ]:
        offers.append(
            pd.DataFrame(
                {
                    "person": test.index,
                    "rule": method,
                    "half": slots(score, 15),
                    "unlimited": np.nan,
                }
            )
        )
    table(
        "forecasts.csv", pd.concat(forecasts).sort_values(["method", "person"]), write
    )
    table("offers.csv", pd.concat(offers).sort_values(["rule", "person"]), write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    forecast(a.cache, a.write)
