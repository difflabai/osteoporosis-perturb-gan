"""Fit and replay the joint resident-use and fall-coverage model across whole homes."""

import argparse
import hashlib
import itertools
import json
import multiprocessing
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
import torch
from source import HERE

sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    load_formulation,
    seeded_cpu_rng,
)

STEPS = (750, 1500, 3000)
FOLDS = ("0", "1", "2", "3", "all")


def fit(fold, setting, seed, write):
    torch.set_num_threads(1)
    rows = pd.read_csv(HERE / "homes.csv")
    if fold != "all":
        rows = rows[(rows.home - 1) % 4 != int(fold)]
    raw = rows[["ever_worn", "fall_coverage"]].to_numpy()
    digest = hashlib.sha256(rows.to_csv(index=False).encode()).hexdigest()
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    x = (raw - mean) / sd
    spec = load_formulation()
    cfg = spec["variants"][setting].copy()
    lr = cfg.pop("lr")
    out = {
        "mean": np.array(mean),
        "sd": np.array(sd),
        "input_sha256": np.array(digest),
        "train_ids": rows.home.to_numpy(),
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            x.shape[1],
            1,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **cfg),
        )
        os.sched_setaffinity(0, affinity)
        (noise,) = (
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        )

        def capture(step):
            if step in STEPS:
                old = noise.sigma
                try:
                    noise.sigma = spec["draw_jitter"]
                    draws = model.sample(0, 4096, seed=8003 + seed)
                    assert (
                        draws.shape == (4096, x.shape[1]) and np.isfinite(draws).all()
                    )
                    out[f"draws_{step}"] = draws.astype(np.float32)
                finally:
                    noise.sigma = old

        model.fit(
            x,
            np.zeros(len(x), dtype=int),
            spec["updates"],
            min_condition_rows=2,
            after_step=capture,
        )
        assert model.trainer.completed_steps == 3000
        for prefix, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for key, value in module.state_dict().items():
                out[f"{prefix}.{key}"] = (
                    value.detach().cpu().numpy().copy()
                    if torch.is_tensor(value)
                    else np.array(json.dumps(value, sort_keys=True))
                )
    path = HERE / "weights" / f"{fold}-{setting}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        temporary = path.with_suffix(f".{os.getpid()}.npz")
        try:
            np.savez_compressed(temporary, **out)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    else:
        with np.load(path) as saved:
            assert set(saved.files) == set(out)
            for key, value in out.items():
                np.testing.assert_array_equal(value, saved[key])
    print(path.name, "saved" if write else "verified", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--fold", choices=FOLDS)
    p.add_argument("--setting", choices=("primary", "challenger"))
    p.add_argument("--seed", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    spec = load_formulation()
    check_pypi(spec)
    print(f"Verified ParticleGAN {spec['release']} and {spec['recipe']}", flush=True)
    jobs = itertools.product(
        [a.fold] if a.fold else FOLDS,
        [a.setting] if a.setting else spec["variants"],
        [a.seed] if a.seed else spec["seeds"],
    )
    with ProcessPoolExecutor(
        max_workers=a.jobs, mp_context=multiprocessing.get_context("spawn")
    ) as pool:
        futures = [pool.submit(fit, *job, a.write) for job in jobs]
        for future in futures:
            future.result()
