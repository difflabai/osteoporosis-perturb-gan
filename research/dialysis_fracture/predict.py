"""Freeze two exposure-group forecasts before loading any held event records."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from data import FEATURES, PROP, baseline, inputs, landmark, records, save
from fit import archive, load_formulation, restore_draws
from sklearn.linear_model import LogisticRegression


def propensity(train, target, use_bmd=True):
    columns = PROP if use_bmd else [name for name in PROP if name != "bmd"]
    x = train[columns]
    med = x.median()
    mean = x.fillna(med).mean()
    sd = x.fillna(med).std(ddof=0).replace(0, 1)
    model = LogisticRegression(C=1).fit((x.fillna(med) - mean) / sd, train.treated)
    return model.predict_proba((target[columns].fillna(med) - mean) / sd)[:, 1]


def predictions(cache, use_bmd):
    torch.set_num_threads(1)
    spec = load_formulation()
    dev = landmark(records(cache, "development"))
    held = baseline(cache).loc[lambda d: ~d.dev].sort_values("person").copy()
    held["dialysis_months"] = 6 - held.dialysis
    assert set(dev.person).isdisjoint(held.person)
    indices = [0, 1, 2, 3] if use_bmd else [0, 1, 3]
    columns = [FEATURES[i] for i in indices]
    x = dev[columns].to_numpy(float)
    mean, sd = x.mean(0), x.std(0)
    target = (held[columns].to_numpy(float) - mean) / sd

    def risk(rows, weights):
        m = LogisticRegression(C=1).fit(
            (rows[:, indices] - mean) / sd, rows[:, -1], sample_weight=weights
        )
        return m.predict_proba(target)[:, 1]

    by_method = {}
    for arm in [0, 1]:
        real, ids, digest = inputs(dev, arm)
        n = len(real)
        predictions = {
            "arm_mean": np.full(len(held), real[:, -1].mean()),
            "logistic": risk(real, np.ones(n)),
        }
        for variant in spec["variants"]:
            both = {}
            for seed in spec["seeds"]:
                with np.load(archive(arm, variant, seed)) as a:
                    assert a["input_sha256"].item() == digest
                    np.testing.assert_array_equal(a["train_ids"], ids)
                    np.testing.assert_array_equal(a["mean"], real.mean(0))
                    np.testing.assert_array_equal(a["sd"], real.std(0))
                    old, fresh = restore_draws(a, spec, variant, seed)
                    for step, draw in [
                        (750, a["draws_750"]),
                        (1500, a["draws_1500"]),
                        (3000, old),
                        ("fresh", fresh),
                    ]:
                        gen = np.clip(
                            draw.astype(float) * a["sd"] + a["mean"],
                            real.min(0),
                            real.max(0),
                        )
                        gen[:, [1, 3, 4]] = (gen[:, [1, 3, 4]] >= 0.5).astype(float)
                        weights = np.r_[np.ones(n), np.full(len(gen), n / len(gen))] / 2
                        prob = risk(np.vstack([real, gen]), weights)
                        both.setdefault(step, []).append(prob)
            for step, est in both.items():
                predictions[f"{variant}_{step}"] = np.mean(est, axis=0)
        for method, p in predictions.items():
            by_method.setdefault(method, held[["person"]].copy())[f"p{arm}"] = p
    rows = []
    exposure = propensity(dev, held, use_bmd)
    for method, df in by_method.items():
        df["difference"] = df.p0 - df.p1
        df["flag"] = df.difference.ge(0.05).astype(int)
        df["p_exposed"] = exposure
        rows.append(df.assign(method=method if use_bmd else method + "_no_bmd"))
    return pd.concat(rows, ignore_index=True)


def freeze(cache, write):
    out = pd.concat([predictions(cache, b) for b in [True, False]], ignore_index=True)
    save(out, "forecasts.csv", write)
    print(out.groupby("method").flag.sum())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    freeze(a.cache, a.write)
