"""Freeze baseline-only scores and reproduce them with restored generators."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import COLUMNS, HERE, SETS, cohort, table, training
from fit import load_formulation, weights
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import restore_draws

RANK_ONLY = ["age", "low_hip_bmd", "high_hip_bsi"]
PRIMARY = "strain_primary_3000"


def neighborhood(samples, y, targets, k):
    prob = []
    for target in targets:
        dist = np.square(samples - target).sum(axis=1)
        cut = np.partition(dist, k - 1)[k - 1]
        inside, tied = dist < cut, dist == cut
        # Split the remaining sample slots evenly at the boundary.
        prob.append((y[inside].sum() + (k - inside.sum()) * y[tied].mean()) / k)
    return np.array(prob)


def pgan(a, draw, targets):
    coords = draw[:, :-1].astype(float)
    outcome = draw[:, -1].astype(float) * a["sd"][-1] + a["mean"][-1]
    z = (targets - a["mean"][:-1]) / a["sd"][:-1]
    return neighborhood(coords, outcome >= 0.5, z, 128)


def forecast(cache, replay, write):
    torch.set_num_threads(1)
    spec = load_formulation()
    batches = training(cache)
    train = cohort(cache, "development", True).dropna(subset=["event"])
    held = cohort(cache, "reserved")
    out = pd.DataFrame(index=held.index)
    if not replay:
        out["age"] = held.Age
        out["low_hip_bmd"] = -held.FTot_BMD
        out["high_hip_bsi"] = held.Ftot_BSI
        out["training_rate"] = train.event.mean()
        for name, cols in {**SETS, "full": COLUMNS}.items():
            clf = make_pipeline(
                StandardScaler(), LogisticRegression(C=1, max_iter=2000)
            )
            clf.fit(train[cols], train.event)
            out[name + "_logistic"] = clf.predict_proba(held[cols])[:, 1]
        x = train[SETS["strain"]].to_numpy()
        sd, mu = x.std(0), x.mean(0)
        out["real10"] = neighborhood(
            (x - mu) / sd,
            train.event.to_numpy(),
            (held[SETS["strain"]].to_numpy() - mu) / sd,
            10,
        )
    for group, cols in SETS.items():
        targets = held[cols].to_numpy()
        _, ids, digest = batches[group]
        assert not set(held.index).intersection(ids)
        for variant in spec["variants"]:
            bucket = {}
            for seed in spec["seeds"]:
                with np.load(weights(group, variant, seed)) as a:
                    assert a["input_sha256"].item() == digest
                    np.testing.assert_array_equal(a["train_ids"], ids)
                    if replay:
                        old, fresh = restore_draws(a, spec, variant, seed)
                        samples = {"3000": old, "fresh": fresh}
                    else:
                        samples = {str(s): a[f"draws_{s}"] for s in (750, 1500, 3000)}
                    for step, draw in samples.items():
                        bucket.setdefault(step, []).append(pgan(a, draw, targets))
            for step, estimates in bucket.items():
                out[f"{group}_{variant}_{step}"] = np.mean(estimates, axis=0)
    if replay:
        original = pd.read_csv(HERE / "forecasts.csv").set_index("record")
        cols = out.filter(like="_3000").columns
        pd.testing.assert_frame_equal(original[cols], out[cols], rtol=1e-10, atol=1e-10)
        out = out.filter(like="_fresh")
    table(out.reset_index(), "fresh.csv" if replay else "forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--replay", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.replay, a.write)
