"""Learn the distribution of Ontario FRS levels within observed outcome classes."""

import argparse
import hashlib
import json
import os
import sys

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


def fit(mode, setting, seed, write):
    spec = load_formulation()
    check_pypi(spec)
    path = HERE / ("retabulated.csv" if mode == "retabulated" else "development.csv")
    obs = pd.read_csv(path)
    population = np.repeat(obs.level.to_numpy(), obs.residents.to_numpy())
    mean, sd = population.mean(), population.std()
    members = {
        "other": np.repeat(obs.level.to_numpy(), (obs.residents - obs.hip).to_numpy()),
        "hip": np.repeat(obs.level.to_numpy(), obs.hip.to_numpy()),
    }
    groups = ["other", "hip"] if mode in ("conditional", "retabulated") else [mode]
    data = np.concatenate([members[g] for g in groups])
    data = ((data - mean) / sd).reshape(-1, 1)
    labels = np.repeat(np.arange(len(groups)), [len(members[g]) for g in groups])
    cfg = spec["variants"][setting].copy()
    lr = cfg.pop("lr")
    out = {
        "mode": np.array(mode),
        "mean": np.array(mean),
        "sd": sd,
        "input_sha256": np.array(hashlib.sha256(path.read_bytes()).hexdigest()),
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
            len(groups),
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
            if step in (750, 1500, 3000):
                old = noise.sigma
                try:
                    noise.sigma = spec["draw_jitter"]
                    for label, group in enumerate(groups):
                        draws = model.sample(label, 4096, seed=8003 + seed)
                        assert draws.shape == (4096, 1) and np.isfinite(draws).all()
                        out[f"draws_{group}_{step}"] = draws[:, 0].astype(np.float32)
                finally:
                    noise.sigma = old

        model.fit(
            data,
            labels,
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
    dst = HERE / "weights" / f"{mode}-{setting}-{seed}.npz"
    if write:
        dst.parent.mkdir(exist_ok=True)
        np.savez_compressed(dst, **out)
    else:
        with np.load(dst) as saved:
            assert set(saved.files) == set(out)
            for key, value in out.items():
                np.testing.assert_array_equal(value, saved[key])
    print(dst.name, "saved" if write else "verified")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=["conditional", "hip", "other", "retabulated"])
    p.add_argument("setting", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    fit(a.mode, a.setting, a.seed, a.write)
