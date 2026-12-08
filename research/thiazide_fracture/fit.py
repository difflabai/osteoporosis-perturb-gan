"""Fit two ALZ settings on early published quarterly hazards from both ALLHAT arms."""

import argparse
import csv
import hashlib
import json
import os
import sys
from importlib.metadata import version

import numpy as np
import torch
from curves import ARMS, ROOT

sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    seeded_cpu_rng,
)


def run(cut, variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    assert hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() == ALZ_SPEC_SHA256
    assert version("particlegan") == spec["release"]
    check_pypi(spec)
    with (ROOT / "early_quarters.csv").open() as handle:
        rows = [r for r in csv.DictReader(handle) if int(r["quarter"]) <= cut]
    labels = np.array([ARMS.index(r["arm"]) for r in rows])
    quarters = np.array([int(r["quarter"]) for r in rows])
    values = np.array([float(r["increment_per_1000"]) for r in rows])
    assert np.array_equal(quarters, np.tile(np.arange(1, cut + 1), 2))
    mean, sd = values.mean(), values.std()
    x = ((values - mean) / sd)[:, None]
    args = spec["variants"][variant].copy()
    lr = args.pop("lr")
    settings = TrainingSettings(**spec["settings"], **args)
    saved = {
        "mean": mean,
        "sd": sd,
        "quarters": quarters,
        "labels": labels,
        "train_sha256": np.array(
            hashlib.sha256(
                np.column_stack((quarters, labels, values)).tobytes()
            ).hexdigest()
        ),
    }
    affinity = os.sched_getaffinity(0)
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1, 2, seed, recipe_name=spec["recipe"], learning_rate=lr, settings=settings
        )
        os.sched_setaffinity(0, affinity)

        def capture(step):
            if step not in (750, 1500, spec["updates"]):
                return
            (noise,) = [
                m
                for m in model.prior.modules()
                if isinstance(m, NormalNoiseManipulator)
            ]
            old = noise.sigma
            noise.sigma = spec["draw_jitter"]
            try:
                for repeat in (0, 1):
                    draws = np.stack(
                        [
                            model.sample(i, 4096, seed=8003 + seed + repeat * 10000)[
                                :, 0
                            ]
                            for i in range(2)
                        ]
                    )
                    hazards = np.maximum(0, draws.astype(float) * sd + mean)
                    assert np.isfinite(hazards).all()
                    saved[f"increment_{step}_{repeat}"] = hazards.mean(axis=1)
                    if step == spec["updates"] and repeat == 0:
                        saved["draws"] = draws
            finally:
                noise.sigma = old

        model.fit(x, labels, spec["updates"], min_condition_rows=2, after_step=capture)
        assert model.trainer.completed_steps == spec["updates"]
        for name, net in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in net.state_dict().items():
                saved[f"{name}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    path = ROOT / "weights" / f"q{cut}-{variant}-{seed}.npz"
    if write:
        path.parent.mkdir(exist_ok=True)
        np.savez_compressed(path, **saved)
    else:
        with np.load(path) as stored:
            assert set(stored.files) == set(saved)
            for k, v in saved.items():
                np.testing.assert_array_equal(stored[k], v)
    print(path.name, "saved" if write else "verified", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cut", type=int, choices=(6, 10))
    p.add_argument("variant", choices=("primary", "challenger"))
    p.add_argument("seed", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))
