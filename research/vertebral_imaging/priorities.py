"""Freeze individual risks and equal-capacity imaging offers before opening target scans."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from fit_models import load_formulation
from inputs import FEATURES, HERE, class_data, cohorts, male_target, save
from scipy.spatial.distance import cdist
from scipy.special import expit, logsumexp
from score import allocation
from sklearn.linear_model import LogisticRegression

BASE = [
    "uniform",
    "age",
    "height_loss",
    "neck",
    "hip_frax",
    "major_frax",
    "logistic",
    "real_kde",
]
STEPS = (750, 1500, 3000)
PRIMARY = "primary_3000"


def log_kernel(points, samples, bandwidth):
    distance = cdist(points, samples, metric="sqeuclidean")
    return logsumexp(-0.5 * distance / bandwidth**2, axis=1) - np.log(len(samples))


def prob(logs, prevalence):
    return expit(logs[1] - logs[0] + np.log(prevalence / (1 - prevalence)))


def coordinates(train, target):
    raw = train[FEATURES].to_numpy()
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    x = (raw - mean) / sd
    z = (target[FEATURES].to_numpy() - mean) / sd
    return x, z, mean, sd, len(x) ** (-1 / 7)


def infer(draws, a, z, m, s, h):
    samples = (draws.astype(float) * a["sd"] + a["mean"] - m) / s
    return log_kernel(z, samples, h)


def predict(cache, write, men=False):
    train, target = cohorts(cache)
    if men:
        target = male_target(cache)
        assert not len(train.index.intersection(target.index))
    x, z, m, s, h = coordinates(train, target)
    y = train.positive.to_numpy()
    prior = y.mean()
    pred = {
        "uniform": np.full(len(z), prior),
        "age": target.age,
        "height_loss": target.loss_cm,
        "neck": -target.neck,
        "hip_frax": target.hip,
        "major_frax": target.major,
        "logistic": LogisticRegression(C=1, solver="lbfgs", max_iter=1500)
        .fit(x, y)
        .predict_proba(z)[:, 1],
        "real_kde": prob([log_kernel(z, x[y == label], h) for label in (0, 1)], prior),
    }
    spec = load_formulation()
    for setting in spec["variants"]:
        for step in STEPS:
            class_logs = []
            for label in (0, 1):
                _, ids, digest = class_data(train, label)
                logs = []
                for seed in spec["seeds"]:
                    with np.load(
                        HERE / "weights" / f"class{label}-{setting}-{seed}.npz"
                    ) as a:
                        assert a["input_sha256"].item() == digest
                        np.testing.assert_array_equal(a["train_ids"], ids)
                        logs.append(infer(a[f"draws_{step}"], a, z, m, s, h))
                class_logs.append(np.stack(logs))
            for i, seed in enumerate(spec["seeds"]):
                pred[f"{setting}_{seed}_{step}"] = prob(
                    [t[i] for t in class_logs], prior
                )
            pred[f"{setting}_{step}"] = prob(
                [logsumexp(t, axis=0) - np.log(len(t)) for t in class_logs], prior
            )
    rows = []
    lower = (target.neck.gt(0.577) & target.hip.lt(3) & target.major.lt(20)).to_numpy()
    for method, values in pred.items():
        lower_offers = np.zeros(len(target))
        lower_offers[lower] = allocation(
            np.asarray(values)[lower], int(lower.sum()) // 4
        )
        rows.append(
            pd.DataFrame(
                {
                    "SEQN": target.index,
                    "method": method,
                    "score": np.asarray(values),
                    "lower_risk_quarter": lower_offers,
                    "quarter": allocation(values, len(z) // 4),
                    "half": allocation(values, len(z) // 2),
                }
            )
        )
    save(
        pd.concat(rows, ignore_index=True),
        "men_priorities.csv" if men else "priorities.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--men", action="store_true")
    a = p.parse_args()
    predict(a.cache, a.write, a.men)
