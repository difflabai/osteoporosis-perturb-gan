"""Fit the ALZ formulation to months of repeat infusions for a recorded trigger."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from events import TRIGGERS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "replication_priorities/risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    load_formulation,
    seeded_cpu_rng,
)


def fit(trigger, setting, seed, write):
    spec = load_formulation()
    check_pypi(spec)
    path = HERE / "source_events.csv"
    obs = pd.read_csv(path)
    assert set(obs.arm) == {"6M", "9M"} and trigger in TRIGGERS
    repeats = obs[obs.status == "repeat"]
    group = repeats[repeats.trigger == trigger]
    assert len(group) >= 2
    mean = float(repeats.month_from_baseline.mean())
    sd = float(repeats.month_from_baseline.std(ddof=0))
    data = ((group.month_from_baseline.to_numpy() - mean) / sd).reshape(-1, 1)
    cfg = spec["variants"][setting].copy()
    lr = cfg.pop("lr")
    out = {
        "trigger": np.array(trigger),
        "mean": np.array(mean),
        "sd": sd,
        "input_sha256": np.array(hashlib.sha256(path.read_bytes()).hexdigest()),
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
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
            if step in (750, 1500, 3000):
                old = noise.sigma
                try:
                    noise.sigma = spec["draw_jitter"]
                    draws = model.sample(0, 4096, seed=8003 + seed)
                    assert draws.shape == (4096, 1) and np.isfinite(draws).all()
                    out[f"draws_{step}"] = draws.astype(np.float32)
                finally:
                    noise.sigma = old

        model.fit(
            data,
            np.zeros(len(data), dtype=int),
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
    dst = HERE / "weights" / f"{trigger}-{setting}-{seed}.npz"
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
    p.add_argument("trigger", choices=TRIGGERS)
    p.add_argument("setting", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    fit(a.trigger, a.setting, a.seed, a.write)
