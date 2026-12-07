"""Fit the ALZ formulation to training participants' paired DASH scores."""

import argparse
import json
import sys

import numpy as np
import torch

from data import FOLDS, ROOT, fold_data, record

sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    load_formulation,
    seeded_cpu_rng,
)


def conditional_predictions(draws, held):
    predictions = []
    for person, baseline, _ in held:
        risk = []
        for generated in draws:
            # Stable tie ordering matters if the generator collapses to repeated values.
            ix = np.argsort(np.abs(generated[:, 0] - baseline), kind="stable")[:410]
            risk.append(
                float(np.clip(np.mean(generated[ix, 1], dtype=np.float64), 0, 100))
            )
        predictions.append({"record": person, "dash_by_arm": risk})
    return predictions


def fit_fold(fold, variant, seed, write):
    spec = load_formulation()
    check_pypi(spec)
    stage, labels, held, digest = fold_data(fold)
    configuration = spec["variants"][variant].copy()
    lr = configuration.pop("lr")
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            2,
            2,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **configuration),
        )
        model.fit(stage / 50 - 1, labels, spec["updates"], min_condition_rows=2)
        if model.trainer.completed_steps != spec["updates"]:
            raise ValueError("Training was incomplete")
        (noise,) = [
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        ]
        if noise.sigma != configuration["prior_sigma"]:
            raise ValueError("Unexpected training noise")
        noise.sigma = spec["draw_jitter"]
        try:
            draws = (
                np.asarray([model.sample(i, 4096, seed=8003 + seed) for i in range(2)])
                + 1
            ) * 50
        finally:
            noise.sigma = configuration["prior_sigma"]
        if draws.shape != (2, 4096, 2) or not np.all(np.isfinite(draws)):
            raise ValueError("Invalid generated scores")
        arrays = {"draws_on_dash_scale": draws}
        for key, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for name, v in module.state_dict().items():
                arrays[f"{key}.{name}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.asarray(json.dumps(v, sort_keys=True))
                )
    name = f"fold{fold}-{variant}-{seed}"
    archive = ROOT / "weights" / f"{name}.npz"
    if write:
        archive.parent.mkdir(exist_ok=True)
        np.savez_compressed(archive, **arrays)
    else:
        with np.load(archive, allow_pickle=False) as stored:
            if set(stored.files) != set(arrays) or any(
                not np.array_equal(stored[k], v) for k, v in arrays.items()
            ):
                raise ValueError("Network or draws did not replay")
    record(
        ROOT / "fits" / f"{name}.json",
        {
            "fold": fold,
            "variant": variant,
            "seed": seed,
            "release": spec["release"],
            "formulation_sha256": ALZ_SPEC_SHA256,
            "training_sha256": digest,
            "updates": spec["updates"],
            "draws_per_arm": 4096,
            "forecasts": conditional_predictions(draws, held),
        },
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fold", type=int, choices=FOLDS)
    p.add_argument("variant", choices=("primary", "challenger"))
    p.add_argument("seed", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    fit_fold(args.fold, args.variant, args.seed, args.write)
