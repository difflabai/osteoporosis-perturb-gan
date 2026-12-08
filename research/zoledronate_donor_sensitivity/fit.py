"""Train the ALZ Unified v17 formulation on each fold's source donors."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    seeded_cpu_rng,
)

STEPS = (750, 1500, 3000)


def fit(fold, variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"] and seed in spec["seeds"]
    check_pypi(spec)
    source = HERE / f"source_{fold}.csv"
    d = pd.read_csv(source)
    cut = np.quantile(d.baseline_eroded_pct, [1 / 3, 2 / 3])
    labels = np.digitize(d.baseline_eroded_pct, cut)
    outcome = d[["log10_ic50"]].to_numpy()
    mean, sd = outcome.mean(), outcome.std()
    assert sd > 0 and np.bincount(labels, minlength=3).min() >= 2
    cfg = spec["variants"][variant].copy()
    lr = cfg.pop("lr")
    stored = {
        "source_sha256": np.array(hashlib.sha256(source.read_bytes()).hexdigest()),
        "cut": cut,
        "mean": mean,
        "sd": sd,
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
            3,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **cfg),
        )
        os.sched_setaffinity(0, affinity)

        def capture(step):
            if step not in STEPS:
                return
            (noise,) = (
                m
                for m in model.prior.modules()
                if isinstance(m, NormalNoiseManipulator)
            )
            old = noise.sigma
            noise.sigma = spec["draw_jitter"]
            try:
                draws = np.stack(
                    [model.sample(k, 4096, seed=8003 + seed) for k in range(3)]
                )
                assert draws.shape == (3, 4096, 1) and np.isfinite(draws).all()
                stored[f"logdraw_{step}"] = draws[:, :, 0].astype(float) * sd + mean
            finally:
                noise.sigma = old

        model.fit(
            (outcome - mean) / sd,
            labels,
            spec["updates"],
            min_condition_rows=2,
            after_step=capture,
        )
        assert model.trainer.completed_steps == spec["updates"]
        for name, mod in (
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ):
            for k, v in mod.state_dict().items():
                stored[f"{name}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    path = HERE / "weights" / f"fold{fold}-{variant}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        np.savez_compressed(path, **stored)
    else:
        with np.load(path) as orig:
            assert set(orig.files) == set(stored)
            for k, v in stored.items():
                np.testing.assert_array_equal(orig[k], v)
    print(path.name, "saved" if write else "verified", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fold", type=int, choices=range(3))
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    fit(args.fold, args.variant, args.seed, args.write)
