"""Fit shared ALZ joint distributions of baseline and follow-up function at one hospital."""

import argparse
import hashlib
import json
import os
import sys
from importlib.metadata import version

import numpy as np
import pandas as pd
import torch

from cohort import ENDS, HERE, table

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

GRID = np.arange(0, 101, 5)
STEPS = (750, 1500, 3000)


def line(x, y):
    # Centering makes the empirical slope stable near the ceiling of the scale.
    cx = x - x.mean()
    den = cx @ cx
    slope = (cx @ (y - y.mean())) / den if den > 1e-10 else 0.0
    return y.mean() + slope * (GRID - x.mean())


def train(variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    assert (
        hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
        and version("particlegan") == spec["release"]
    )
    check_pypi(spec)
    source = HERE / "development.csv"
    d = pd.read_csv(source)
    groups = [d[["baseline", e]].dropna().to_numpy() for e in ENDS]
    obs = np.vstack(groups)
    labels = np.repeat(np.arange(len(ENDS)), [len(g) for g in groups])
    mean, sd = obs.mean(axis=0), obs.std(axis=0)
    features = (obs - mean) / sd
    config = spec["variants"][variant].copy()
    lr = config.pop("lr")
    settings = TrainingSettings(**spec["settings"], **config)
    saved = {
        "development_sha256": np.array(hashlib.sha256(source.read_bytes()).hexdigest()),
        "mean": mean,
        "sd": sd,
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            2,
            len(ENDS),
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=settings,
        )
        os.sched_setaffinity(0, affinity)

        def capture(step):
            if step not in STEPS:
                return
            (noise,) = [
                m
                for m in model.prior.modules()
                if isinstance(m, NormalNoiseManipulator)
            ]
            old = noise.sigma
            noise.sigma = spec["draw_jitter"]
            try:
                draws = np.stack(
                    [model.sample(k, 4096, seed=8003 + seed) for k in range(len(ENDS))]
                )
                assert np.isfinite(draws).all()
                unscaled = draws.astype(float) * sd + mean
                saved[f"forecast_{step}"] = np.stack(
                    [np.clip(line(*g.T), 0, 100) for g in unscaled]
                )
                if step == spec["updates"]:
                    saved["draws"] = draws
            finally:
                noise.sigma = old

        model.fit(
            features, labels, spec["updates"], min_condition_rows=2, after_step=capture
        )
        assert model.trainer.completed_steps == spec["updates"]
        for net, module in (
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ):
            for k, v in module.state_dict().items():
                saved[f"{net}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    path = HERE / "weights" / f"{variant}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        np.savez_compressed(path, **saved)
    else:
        with np.load(path) as prev:
            assert set(prev.files) == set(saved)
            for k, v in saved.items():
                np.testing.assert_array_equal(prev[k], v)
    print(path.name, "saved" if write else "verified", flush=True)


def freeze(write):
    src = pd.read_csv(HERE / "development.csv")
    outputs = {}
    for k, e in enumerate(ENDS):
        d = src[["baseline", e]].dropna()
        x, y = d.to_numpy().T
        cat = np.digitize(x, [65, 90])
        bands = np.digitize(GRID, [65, 90])
        outputs[e] = {
            "mean": np.repeat(y.mean(), len(GRID)),
            "baseline": GRID,
            "empirical_line": np.clip(line(x, y), 0, 100),
            "empirical_bands": np.array(
                [y[cat == b].mean() if (cat == b).any() else y.mean() for b in bands]
            ),
        }
    checkpoints = []
    for variant in ("primary", "challenger"):
        fits = {}
        for seed in (22, 251):
            with np.load(HERE / "weights" / f"{variant}-{seed}.npz") as w:
                fits[seed] = w["forecast_3000"]
                for step in STEPS:
                    for e, values in zip(ENDS, w[f"forecast_{step}"], strict=True):
                        checkpoints.extend(
                            (variant, seed, step, e, b, f)
                            for b, f in zip(GRID, values, strict=True)
                        )
        for i, e in enumerate(ENDS):
            outputs[e][variant] = (fits[22][i] + fits[251][i]) / 2
    pred = pd.concat(
        [
            pd.DataFrame(v).assign(endpoint=e, baseline_score=GRID)
            for e, v in outputs.items()
        ],
        ignore_index=True,
    )
    table(pred, "forecasts.csv", write)
    table(
        pd.DataFrame(
            checkpoints,
            columns=["variant", "seed", "updates", "endpoint", "baseline", "forecast"],
        ),
        "checkpoints.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("job", choices=["primary", "challenger", "freeze"])
    p.add_argument("seed", type=int, nargs="?", choices=[22, 251])
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    if a.job == "freeze":
        freeze(a.write)
    else:
        train(a.job, a.seed, a.write)
