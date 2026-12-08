"""Forecast both assigned and alternative hip scores before opening held outcomes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import ARMS, FEATURES, baseline, get_rows, table, training
from fit import archive, load_formulation, restore_draws
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler


def neighbors(x, y, queries, count):
    dist = ((queries[:, None, :] - x[None, :, :]) ** 2).sum(axis=2)
    order = np.argsort(dist, axis=1, kind="stable")[:, :count]
    return np.mean(y[order], axis=1)


def forecast(cache, write):
    torch.set_num_threads(1)
    spec = load_formulation()
    held = baseline(get_rows(cache)).query("held")
    queries = held[FEATURES].to_numpy()
    models = {}
    coverage = []
    for arm, (raw, ids, digest) in training(cache).items():
        assert not set(held.index) & set(ids)
        x, y = raw[:, :2], raw[:, 2]
        scaler = StandardScaler().fit(x)
        z = scaler.transform(queries)
        estimate = {
            "mean": np.full(len(queries), y.mean()),
            "ridge": Ridge(alpha=1).fit(scaler.transform(x), y).predict(z),
            "neighbors": neighbors(scaler.transform(x), y, z, 5),
        }
        for variant in spec["variants"]:
            bag = {}
            for seed in spec["seeds"]:
                with np.load(archive(arm, variant, seed)) as a:
                    np.testing.assert_array_equal(a["train_ids"], ids)
                    assert a["input_sha256"].item() == digest
                    final, fresh = restore_draws(a, spec, variant, seed)
                    draws = {
                        "750": a["draws_750"],
                        "1500": a["draws_1500"],
                        "3000": final,
                        "fresh": fresh,
                    }
                    for step, s in draws.items():
                        pred = neighbors(
                            s[:, :2].astype(float), s[:, 2].astype(float), z, 128
                        )
                        bag.setdefault(step, []).append(
                            a["mean"][2] + a["sd"][2] * pred
                        )
                        inside = ((z >= s[:, :2].min(0)) & (z <= s[:, :2].max(0))).all(
                            1
                        )
                        observed = ((queries >= x.min(0)) & (queries <= x.max(0))).all(
                            1
                        )
                        coverage.append(
                            {
                                "arm": arm,
                                "variant": variant,
                                "seed": seed,
                                "step": step,
                                "held": len(z),
                                "in_generated_box": inside.sum(),
                                "in_training_box": observed.sum(),
                            }
                        )
            estimate.update(
                {f"{variant}_{s}": np.mean(v, axis=0) for s, v in bag.items()}
            )
        models[arm] = {name: np.clip(v, 0, 100) for name, v in estimate.items()}
    frames = []
    for method in models[ARMS[0]]:
        d = pd.DataFrame({a: models[a][method] for a in ARMS}, index=held.index)
        d["gain"] = d.teriparatide - d.placebo
        d["offer8"] = d.gain >= 8
        frames.append(d.assign(method=method).reset_index())
    table("forecasts.csv", pd.concat(frames, ignore_index=True), write)
    table("support.csv", coverage, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)
