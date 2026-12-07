"""Fit three recovery states to the randomized pilot and verify archived draws."""

import argparse
import hashlib
import json
import sys

import numpy as np
import torch
from study import ROOT, counts, decode, load

sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    load_formulation,
    seeded_cpu_rng,
)


def run(variant, seed, write):
    spec = load_formulation()
    check_pypi(spec)
    config = spec["variants"][variant].copy()
    lr = config.pop("lr")
    table = counts(load("pilot"))
    n = table.sum(axis=1)
    y = np.repeat(np.tile([-1.0, 0.0, 1.0], len(n)), table.ravel())[:, None]
    label = np.repeat(np.arange(len(n)), n)
    data = {
        "source_sha256": np.array(
            hashlib.sha256((ROOT / "pilot.json").read_bytes()).hexdigest()
        )
    }
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
            len(n),
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **config),
        )

        def capture(step):
            if step not in (750, 1500, spec["updates"]):
                return
            (noise,) = [
                m
                for m in model.prior.modules()
                if isinstance(m, NormalNoiseManipulator)
            ]
            if noise.sigma != config["prior_sigma"]:
                raise ValueError("Unexpected training jitter")
            noise.sigma = spec["draw_jitter"]
            try:
                draws = np.stack(
                    [model.sample(i, 4096, seed=8003 + seed) for i in range(len(n))]
                )
            finally:
                noise.sigma = config["prior_sigma"]
            if draws.shape != (2, 4096, 1) or not np.isfinite(draws).all():
                raise ValueError("Incomplete or invalid draws")
            data[f"rates_{step}"] = decode(draws)
            if step == spec["updates"]:
                data["draws"] = draws

        model.fit(y, label, spec["updates"], min_condition_rows=2, after_step=capture)
        if model.trainer.completed_steps != spec["updates"]:
            raise ValueError("Incomplete fit")
        for prefix, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in module.state_dict().items():
                data[f"{prefix}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
    archive = ROOT / "weights" / f"{variant}-{seed}.npz"
    if write:
        archive.parent.mkdir(exist_ok=True)
        np.savez_compressed(archive, **data)
    else:
        with np.load(archive, allow_pickle=False) as saved:
            if set(saved.files) != set(data) or any(
                not np.array_equal(v, saved[k]) for k, v in data.items()
            ):
                raise ValueError(f"Refit differs for {archive.name}")
    print(variant, seed, data["rates_3000"].tolist(), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))
