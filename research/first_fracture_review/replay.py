"""Restore trained weights, reproduce archived draws, and sample new fracture forecasts."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import FEATURES, HERE, split, table
from forecast import conditional

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    load_formulation,
    seeded_cpu_rng,
)


def replay(cache, write):
    spec = load_formulation()
    folds = []
    cpus = os.sched_getaffinity(0)
    for fold in range(4):
        train, target, y, raw, digest = split(cache, fold)
        frame = pd.DataFrame(index=target.index)
        for variant in spec["variants"]:
            for seed in spec["seeds"]:
                with (
                    np.load(HERE / "weights" / f"{fold}-{variant}-{seed}.npz") as a,
                    seeded_cpu_rng(seed),
                ):
                    assert a["input_sha256"].item() == digest
                    np.testing.assert_array_equal(a["train_ids"], train.index[y.known])
                    cfg = spec["variants"][variant].copy()
                    lr = cfg.pop("lr")
                    model = ConditionalPGAN(
                        raw.shape[1],
                        1,
                        seed,
                        recipe_name=spec["recipe"],
                        learning_rate=lr,
                        settings=TrainingSettings(**spec["settings"], **cfg),
                    )
                    os.sched_setaffinity(0, cpus)
                    for name, mod in [
                        ("generator", model.G),
                        ("critic", model.D),
                        ("prior", model.prior),
                    ]:
                        state = {}
                        for key in mod.state_dict():
                            val = a[f"{name}.{key}"]
                            state[key] = (
                                json.loads(val.item())
                                if key.endswith("_extra_state")
                                else torch.from_numpy(val)
                            )
                        mod.load_state_dict(state, strict=True)
                    (noise,) = (
                        m
                        for m in model.prior.modules()
                        if isinstance(m, NormalNoiseManipulator)
                    )
                    noise.sigma = spec["draw_jitter"]
                    draws = model.sample(0, 4096, seed=8003 + seed).astype(np.float32)
                    np.testing.assert_array_equal(draws, a["draws_3000"])
                    fresh = model.sample(0, 4096, seed=9003 + seed).astype(np.float32)
                    mean, sd = a["mean"], a["sd"]
                    pts = (target[FEATURES].to_numpy() - mean[:-1]) / sd[:-1]
                    for key, arr in [("original", draws), ("fresh", fresh)]:
                        frame[f"{key}_{variant}_{seed}"] = conditional(
                            arr, pts, mean, sd
                        )
        folds.append(frame)
    result = pd.concat(folds).groupby(level=0).mean()
    saved = pd.read_csv(HERE / "forecasts.csv").set_index("source_row")
    assert saved.index.equals(result.index)
    for v in spec["variants"]:
        for s in spec["seeds"]:
            np.testing.assert_allclose(
                result[f"original_{v}_{s}"], saved[f"{v}_{s}_3000"], atol=1e-10, rtol=0
            )
    table(result.filter(like="fresh").reset_index(), "fresh_inference.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    replay(a.cache, a.write)
