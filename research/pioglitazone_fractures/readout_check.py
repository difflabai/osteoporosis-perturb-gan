"""Restore the frozen models and check whether thresholding hid a treatment contrast."""

import argparse
import json
import sys

import numpy as np
import torch
from data import CONDITIONS, ROOT, STUDIES, record

sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    load_formulation,
    seeded_cpu_rng,
)


def inspect(held, variant, seed, spec):
    key = f"{held}-{variant}-{seed}"
    fit = json.loads((ROOT / "fits" / f"{key}.json").read_text())
    config = spec["variants"][variant].copy()
    lr = config.pop("lr")
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
            len(CONDITIONS),
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **config),
        )
        with np.load(ROOT / "weights" / f"{key}.npz", allow_pickle=False) as weights:
            for part, module in (
                ("generator", model.G),
                ("critic", model.D),
                ("prior", model.prior),
            ):
                state = {}
                for name, ref in module.state_dict().items():
                    val = weights[f"{part}.{name}"]
                    state[name] = (
                        torch.as_tensor(val)
                        if torch.is_tensor(ref)
                        else json.loads(val.item())
                    )
                module.load_state_dict(state, strict=True)
        (noise,) = [
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        ]
        noise.sigma = spec["draw_jitter"]
        draws = np.stack(
            [
                model.sample(i, fit["draws"], seed=8003 + seed).ravel()
                for i in range(len(CONDITIONS))
            ]
        )
    if (
        not np.isfinite(draws).all()
        or list(np.sum(draws > 0, axis=1)) != fit["fracture_draws"]
    ):
        raise ValueError("Restored generator did not reproduce frozen event counts")
    shift = np.abs(draws[1::2] - draws[::2])
    soft = np.clip((draws + 1) / 2, 0, 1).mean(axis=1)
    return {
        "hard_counts": fit["fracture_draws"],
        "continuous_mean": soft.tolist(),
        "continuous_drug_minus_placebo": (soft[1::2] - soft[::2]).tolist(),
        "max_absolute_same_noise_shift": shift.max(axis=1).tolist(),
        "mean_absolute_same_noise_shift": shift.mean(axis=1).tolist(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    write = p.parse_args().write
    torch.set_num_threads(1)
    spec = load_formulation()
    output = {
        f"{held}-{v}-{s}": inspect(held, v, s, spec)
        for held in STUDIES
        for v in spec["variants"]
        for s in spec["seeds"]
    }
    record(ROOT / "readout_diagnostic.json", output, write)
