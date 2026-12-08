"""Make out-of-time, resident-disjoint rankings without reading any held-out outcome."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, csv_file, features, split
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import PoissonRegressor

STEPS = (750, 1500, 3000)
BASE = ["random", "recent_count", "annual_mean", "poisson", "boosting"]
PRIMARY = "primary_both_3000"


def conditional(draws, targets, max_count, y_mean, y_sd):
    counts = np.expm1(
        np.clip(draws[:, -1].astype(float) * y_sd + y_mean, 0, np.log1p(max_count))
    )
    xyz = draws[:, :-1].astype(float)
    result = []
    for point in targets:
        distances = ((xyz - point) ** 2).sum(axis=1)
        edge = np.partition(distances, 127)[127]
        near = distances < edge
        tied = distances == edge
        result.append(
            (counts[near].sum() + (128 - near.sum()) * counts[tied].mean()) / 128
        )
    return np.array(result)


def predict(cache):
    folds = []
    for fold in range(4):
        train, test, y, raw, digest = split(cache, fold)
        assert train.YEAR_T.max() + 1 <= test.YEAR_T.min()
        mu, sd = raw.mean(0), raw.std(0)
        train_x = (raw[:, :-1] - mu[:-1]) / sd[:-1]
        test_x = (features(test) - mu[:-1]) / sd[:-1]
        out = test[["YEAR_T", "fold"]].copy()
        out["random"] = y.mean()
        out["recent_count"] = test.FALL_COUNT_T
        out["annual_mean"] = test.MEAN_FALLS_OBSERVED_T
        estimators = {
            "poisson": PoissonRegressor(alpha=0.1, max_iter=500, tol=1e-9),
            "boosting": HistGradientBoostingRegressor(
                loss="poisson",
                max_iter=80,
                max_depth=2,
                min_samples_leaf=20,
                l2_regularization=1.0,
                early_stopping=False,
                random_state=22,
            ),
        }
        for name, model in estimators.items():
            out[name] = model.fit(train_x, y).predict(test_x)
        for setting in ["primary", "challenger"]:
            for seed in [22, 251]:
                with np.load(
                    HERE / "weights" / f"{fold}-{setting}-{seed}.npz"
                ) as weights:
                    assert weights["input_sha256"].item() == digest
                    np.testing.assert_array_equal(weights["train_ids"], train.index)
                    np.testing.assert_allclose(weights["mean"], mu)
                    np.testing.assert_allclose(weights["sd"], sd)
                    for step in STEPS:
                        out[f"{setting}_{seed}_{step}"] = conditional(
                            weights[f"draws_{step}"], test_x, y.max(), mu[-1], sd[-1]
                        )
            for step in STEPS:
                out[f"{setting}_both_{step}"] = (
                    out[f"{setting}_22_{step}"] + out[f"{setting}_251_{step}"]
                ) / 2
        folds.append(out)
    results = pd.concat(folds).sort_index()
    assert results.index.is_unique and np.isfinite(results.to_numpy()).all()
    # An uninformed ranking gives every resident equal priority within a year.
    # Its count forecast uses pooled training means independent of that year's labels.
    return results.reset_index()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(predict(a.cache), "forecasts.csv", a.write)
