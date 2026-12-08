"""Generate independent latent samples from each fitted network and compare the readout."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from data import FEATURES, HERE, participants, save
from predict_bmd import conditional

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    load_formulation,
    seeded_cpu_rng,
)


def replay(cache, write):
    pts = participants(cache, "H")
    spec = load_formulation()
    affinity = os.sched_getaffinity(0)
    result = pd.DataFrame(index=pts.index)
    archived = pd.read_csv(HERE / "forecasts.csv").set_index("SEQN")
    assert pts.index.equals(archived.index)
    for variant in spec["variants"]:
        original = []
        for seed in spec["seeds"]:
            cfg = spec["variants"][variant].copy()
            lr = cfg.pop("lr")
            with (
                np.load(HERE / "weights" / f"{variant}-{seed}.npz") as a,
                seeded_cpu_rng(seed),
            ):
                model = ConditionalPGAN(
                    len(FEATURES) + 1,
                    1,
                    seed,
                    recipe_name=spec["recipe"],
                    learning_rate=lr,
                    settings=TrainingSettings(**spec["settings"], **cfg),
                )
                os.sched_setaffinity(0, affinity)
                for prefix, module in [
                    ("generator", model.G),
                    ("critic", model.D),
                    ("prior", model.prior),
                ]:
                    state = {}
                    for k in module.state_dict():
                        val = a[f"{prefix}.{k}"]
                        state[k] = (
                            json.loads(val.item())
                            if k.endswith("_extra_state")
                            else torch.from_numpy(val)
                        )
                    module.load_state_dict(state, strict=True)
                (noise,) = (
                    m
                    for m in model.prior.modules()
                    if isinstance(m, NormalNoiseManipulator)
                )
                noise.sigma = spec["draw_jitter"]
                mean, sd = a["mean"], a["sd"]
                x = (pts[FEATURES].to_numpy() - mean[:-1]) / sd[:-1]
                draws = model.sample(0, 4096, seed=8003 + seed).astype(np.float32)
                np.testing.assert_array_equal(draws, a["draws_3000"])
                original.append(conditional(draws, x, mean, sd))
                fresh = model.sample(0, 4096, seed=9003 + seed).astype(np.float32)
                vals = conditional(fresh, x, mean, sd)
                result[f"{variant}_{seed}_prob"] = vals[:, 0]
                result[f"{variant}_{seed}_bmd"] = vals[:, 1]
        np.testing.assert_allclose(
            np.mean(original, axis=0),
            archived[[f"{variant}_prob_3000", f"{variant}_bmd_3000"]],
            atol=1e-10,
            rtol=0,
        )
    save(result.reset_index(), "fresh_inference.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    replay(a.cache, a.write)
