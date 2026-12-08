"""Freeze estimates before comparing them with reserved ionized calcium."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from fit_calcium import load_formulation, weight
from hospital import eicu, mimic
from inputs import FEATURES, save, survey, training
from scipy.spatial.distance import cdist
from sklearn.linear_model import LinearRegression, LogisticRegression


def neighbors(points, samples, ion):
    """Average the 128 nearest outcomes, sharing the last neighbor across equal distances."""
    queries, inverse = np.unique(points, axis=0, return_inverse=True)
    means = []
    for batch in np.array_split(queries, max(1, (len(queries) + 127) // 128)):
        distance = cdist(batch, samples, metric="sqeuclidean")
        cutoff = np.partition(distance, 127, axis=1)[:, 127, None]
        inside = distance < cutoff
        tie = distance == cutoff
        w = inside + tie * ((128 - inside.sum(axis=1)) / tie.sum(axis=1))[:, None]
        means.extend(w @ np.column_stack([ion, ion < 1.15]) / 128)
    return np.asarray(means)[inverse]


def from_draws(a, draw, x):
    points = (x - a["mean"][:2]) / a["sd"][:2]
    ion = draw[:, 2].astype(float) * a["sd"][2] + a["mean"][2]
    return neighbors(points, draw[:, :2], ion)


def predict(train, target, cache):
    spec = load_formulation()
    x = target[FEATURES].to_numpy(float)
    z = train[FEATURES].to_numpy(float)
    mean, sd = z.mean(axis=0), z.std(axis=0)
    zs = (z - mean) / sd
    xs = (x - mean) / sd
    y = train.ion.to_numpy()
    d = pd.DataFrame(index=target.index)
    adjusted = np.round(target.total + 0.02 * (40 - target.albumin), 10)
    d["risk_uniform"] = np.mean(y < 1.15)
    d["mean_uniform"] = np.mean(y)
    d["risk_total"] = -target.total
    d["risk_payne"] = -adjusted
    d["mean_linear"] = LinearRegression().fit(zs, y).predict(xs)
    d["risk_linear"] = -d.mean_linear
    d["risk_logistic"] = LogisticRegression().fit(zs, y < 1.15).predict_proba(xs)[:, 1]
    d[["mean_real", "risk_real"]] = neighbors(xs, zs, y)
    _, ids, digest = training(cache)
    for variant in spec["variants"]:
        estimates = {step: [] for step in (750, 1500, 3000)}
        for seed in spec["seeds"]:
            with np.load(weight(variant, seed)) as a:
                assert a["input_sha256"].item() == digest
                np.testing.assert_array_equal(a["train_ids"], ids)
                for step, group in estimates.items():
                    group.append(from_draws(a, a[f"draws_{step}"], x))
        for step, group in estimates.items():
            d[[f"mean_{variant}_{step}", f"risk_{variant}_{step}"]] = np.mean(
                group, axis=0
            )
    return d


def digest_frame(df):
    return hashlib.sha256(
        df.to_csv(float_format="%.11g", lineterminator="\n").encode()
    ).hexdigest()


def forecast(cache, write):
    train = survey(cache, 1, True)
    calibration = predict(train, train, cache)
    thresholds = []
    for col in calibration.filter(like="risk_"):
        low = calibration.loc[train.ion < 1.15, col].sort_values(ascending=False)
        threshold = low.iloc[int(np.ceil(0.9 * len(low))) - 1]
        # Canonical precision is shared by the frozen cutoffs and forecasts.
        threshold = float(format(threshold, ".11g"))
        thresholds.append({"method": col[5:], "threshold": threshold})
    save(pd.DataFrame(thresholds), "thresholds.csv", write)
    hashes = []
    for label, frame in [
        ("survey", survey(cache, 2)),
        ("mimic", mimic(cache)),
        ("eicu", eicu(cache)),
    ]:
        scores = predict(train, frame, cache)
        if label == "survey":
            save(scores.reset_index(), "forecasts.csv", write)
        else:
            hashes.append(
                {
                    "cohort": label,
                    "n": len(scores),
                    "sites": frame.site.nunique(),
                    "sha256": digest_frame(scores),
                }
            )
            scores.to_csv(
                cache / f"{label}-forecasts.csv",
                float_format="%.11g",
                lineterminator="\n",
            )
    save(pd.DataFrame(hashes), "hospital_forecast_hashes.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)
