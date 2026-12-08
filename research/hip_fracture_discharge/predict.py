"""Freeze discharge forecasts and year-specific review offers before outcome access."""

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from fit import archive, load_formulation, restore_draws
from registry import BINARY, FEATURES, admission, inputs, save, training
from sklearn.linear_model import LogisticRegression


def readout(fit_rows, weights, x, mean, sd):
    model = LogisticRegression(C=1, max_iter=1000)
    model.fit((fit_rows[:, :-1] - mean) / sd, fit_rows[:, -1], sample_weight=weights)
    return model.predict_proba((x - mean) / sd)[:, 1]


def choices(frame, score, allowed):
    offers = pd.Series(0, index=frame.index)
    for _, group in frame.assign(score=score, allowed=allowed).groupby("year"):
        ranked = group[group.allowed].sort_values(
            ["score", "key"], ascending=[False, True]
        )
        offers.loc[ranked.head(len(group) // 4).index] = 1
    return offers


def predict(cache, write):
    d = admission(cache)
    held = d[d.pool & d.held].sort_values("key").reset_index(drop=True)
    train = training(cache)
    assert train.FLS.eq(0).all() and set(train.key).isdisjoint(held.key)
    raw, ids, digest = inputs(train)
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    x = held[FEATURES].fillna(train[FEATURES].median()).to_numpy()
    out = held[["key", "year"]].copy()
    out["p_constant"] = raw[:, -1].mean()
    out["p_logistic"] = readout(raw, None, x, mean[:-1], sd[:-1])
    spec = load_formulation()
    torch.set_num_threads(1)
    diagnostics = []
    for variant in spec["variants"]:
        ensemble = defaultdict(list)
        for seed in spec["seeds"]:
            with np.load(archive(variant, seed)) as ckpt:
                assert ckpt["input_sha256"].item() == digest
                np.testing.assert_array_equal(ckpt["train_ids"], ids)
                np.testing.assert_array_equal(ckpt["mean"], mean)
                np.testing.assert_array_equal(ckpt["sd"], sd)
                _, fresh = restore_draws(ckpt, spec, variant, seed)
                samples = {
                    str(step): ckpt[f"draws_{step}"] for step in (750, 1500, 3000)
                }
                samples["fresh"] = fresh
                for label, draws in samples.items():
                    fake = np.clip(draws * sd + mean, raw.min(axis=0), raw.max(axis=0))
                    for j in [*BINARY, -1]:
                        fake[:, j] = fake[:, j] >= 0.5
                    diagnostics.append(
                        {
                            "variant": variant,
                            "seed": seed,
                            "checkpoint": label,
                            "draws": len(fake),
                            "events": int(fake[:, -1].sum()),
                        }
                    )
                    weights = np.r_[
                        np.full(len(raw), 0.5),
                        np.full(len(fake), len(raw) / (2 * len(fake))),
                    ]
                    ensemble[label].append(
                        readout(np.vstack([raw, fake]), weights, x, mean[:-1], sd[:-1])
                    )
        for label, estimates in ensemble.items():
            out[f"p_{variant}_{label}"] = np.mean(estimates, axis=0)
    for col in [c for c in out if c.startswith("p_") and c != "p_constant"]:
        out["offer_" + col[2:]] = choices(out, out[col], True)
    out["offer_age"] = choices(out, held.Age, True)
    out["offer_bmd_age"] = choices(out, held.Age, held.BMD.eq(1))
    n = out.groupby("year").key.transform("size")
    out["offer_lottery"] = (n // 4) / n
    save(out, "forecasts", write)
    save(pd.DataFrame(diagnostics), "draws", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    predict(args.cache, args.write)
