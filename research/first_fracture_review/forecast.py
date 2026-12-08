"""Make out-of-fold and held-out treatment-group forecasts using source outcomes only."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from statsmodels.duration.hazard_regression import PHReg

from cohort import FEATURES, HERE, HORIZON, split, table

BASE = ["uniform", "older_age", "lower_bmi", "ridge", "cox"]
PRIMARY = "primary_both_3000"
STEPS = (750, 1500, 3000)


def conditional(draws, points, mean, sd):
    events = draws[:, -1].astype(float) * sd[-1] + mean[-1] >= 0.5
    sims = draws[:, :-1].astype(float)
    probs = []
    for point in points:
        distance = ((sims - point) ** 2).sum(axis=1)
        edge = np.partition(distance, 127)[127]
        near, tied = distance < edge, distance == edge
        probs.append(
            (events[near].sum() + (128 - near.sum()) * events[tied].mean()) / 128
        )
    return np.array(probs)


def cox_forecast(train_x, y, target_x):
    times = np.minimum(y.time.to_numpy(), HORIZON)
    event = y.event.to_numpy()
    model = PHReg(times, train_x, status=event, ties="breslow").fit(disp=False)
    train_risk = np.exp(train_x @ model.params)
    event_time, multiplicity = np.unique(times[event], return_counts=True)
    base = sum(
        d / train_risk[times >= t].sum() for t, d in zip(event_time, multiplicity)
    )
    return -np.expm1(-base * np.exp(target_x @ model.params))


def predict(cache, external=None):
    folds = []
    for fold in range(4):
        train, target, y, raw, digest = split(cache, fold)
        if external is not None:
            target = external
        mean, sd = raw.mean(0), raw.std(0)
        train_x = (train[FEATURES].to_numpy() - mean[:-1]) / sd[:-1]
        target_x = (target[FEATURES].to_numpy() - mean[:-1]) / sd[:-1]
        out = pd.DataFrame(index=target.index)
        if external is None:
            out["group"] = target.group.astype(int)
        # Uniform selection must also tie across the four source evaluation folds.
        out["uniform"] = 0.0
        out["older_age"] = target.Age
        out["lower_bmi"] = -target.BMI
        out["source_prevalence"] = y.loc[y.known, "event"].mean()
        ridge = LogisticRegression(C=1, tol=1e-9, max_iter=1000).fit(
            train_x[y.known], y.loc[y.known, "event"]
        )
        out["ridge"] = ridge.predict_proba(target_x)[:, 1]
        out["cox"] = cox_forecast(train_x, y, target_x)
        for setting in ("primary", "challenger"):
            for seed in (22, 251):
                with np.load(
                    HERE / "weights" / f"{fold}-{setting}-{seed}.npz"
                ) as archive:
                    assert archive["input_sha256"].item() == digest
                    np.testing.assert_array_equal(
                        archive["train_ids"], train.index[y.known]
                    )
                    np.testing.assert_array_equal(archive["mean"], mean)
                    for step in STEPS:
                        out[f"{setting}_{seed}_{step}"] = conditional(
                            archive[f"draws_{step}"], target_x, mean, sd
                        )
            for step in STEPS:
                out[f"{setting}_both_{step}"] = out[
                    [f"{setting}_{s}_{step}" for s in (22, 251)]
                ].mean(axis=1)
        folds.append(out)
    all_preds = pd.concat(folds)
    contributors = all_preds.groupby(level=0).size()
    out = all_preds.groupby(level=0).mean()
    if external is None:
        np.testing.assert_array_equal(contributors, np.where(out.group == 3, 4, 1))
        out["group"] = out.group.astype(int)
        assert len(out) == 1208
    else:
        assert contributors.eq(4).all() and out.index.equals(external.index)
        out["ost"] = -np.trunc(0.2 * (external.weight - external.Age))
    assert not out.isna().any().any()
    return out.reset_index()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    table(predict(a.cache), "forecasts.csv", a.write)
