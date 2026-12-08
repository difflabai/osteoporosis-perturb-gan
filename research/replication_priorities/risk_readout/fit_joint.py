"""Fit and verify a single unconditional distribution using the reference ALZ recipe."""

import json
import os

import numpy as np
import torch
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    load_formulation,
    seeded_cpu_rng,
)

STEPS = (750, 1500, 3000)


def fit_joint(raw, train_ids, digest, setting, seed, path, write):
    torch.set_num_threads(1)
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    x = (raw - mean) / sd
    spec = load_formulation()
    cfg = spec["variants"][setting].copy()
    lr = cfg.pop("lr")
    out = {
        "mean": np.array(mean),
        "sd": np.array(sd),
        "input_sha256": np.array(digest),
        "train_ids": train_ids,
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


def restore_draws(archive, spec, variant, seed):
    cpus = os.sched_getaffinity(0)
    cfg = spec["variants"][variant].copy()
    lr = cfg.pop("lr")
    with seeded_cpu_rng(seed):
        try:
            model = ConditionalPGAN(
                len(archive["mean"]),
                1,
                seed,
                recipe_name=spec["recipe"],
                learning_rate=lr,
                settings=TrainingSettings(**spec["settings"], **cfg),
            )
        finally:
            os.sched_setaffinity(0, cpus)
        for prefix, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            state = {}
            for key, default in module.state_dict().items():
                data = archive[f"{prefix}.{key}"]
                state[key] = (
                    torch.from_numpy(data.copy())
                    if torch.is_tensor(default)
                    else json.loads(data.item())
                )
            module.load_state_dict(state)
        (noise,) = (
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        )
        noise.sigma = spec["draw_jitter"]
        orig = model.sample(0, 4096, seed=8003 + seed).astype(np.float32)
        fresh = model.sample(0, 4096, seed=9003 + seed).astype(np.float32)
        np.testing.assert_array_equal(orig, archive["draws_3000"])
        assert not np.array_equal(orig, fresh)
        return orig, fresh
