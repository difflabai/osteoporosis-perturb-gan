"""Predict four-week walking dependency from ordinal scores observed in other arms."""

import argparse
import hashlib
import json
import sys

import numpy as np
import torch

from source import ARMS, ROOT, store

sys.path.insert(0, str(ROOT.parent / "replication_priorities" / "risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    ConditionalPGAN,
    TrainingSettings,
    check_pypi,
    load_formulation,
    readouts,
    seeded_cpu_rng,
)


def fit(held, variant, seed, spec):
    path = ROOT / "training" / f"{held}.json"
    hist = np.array(json.loads(path.read_text()), dtype=int)
    if hist.shape != (2, 6) or (hist < 0).any() or (hist.sum(axis=1) < 2).any():
        raise ValueError("Insufficient training data for a walking category")
    scores = np.repeat(np.tile((3.5 - np.arange(6)) / 3.5, 2), hist.ravel())
    labels = np.repeat(np.arange(2), hist.sum(axis=1))
    config = spec["variants"][variant].copy()
    lr = config.pop("lr")
    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
            2,
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=TrainingSettings(**spec["settings"], **config),
        )
        model.fit(scores[:, None], labels, spec["updates"], min_condition_rows=2)
        if model.trainer.completed_steps != spec["updates"]:
            raise ValueError("Incomplete training")
        hard, _ = readouts(model, 2, seed, spec)
    return {
        "held_arm": held,
        "variant": variant,
        "seed": seed,
        "release": spec["release"],
        "formulation_sha256": ALZ_SPEC_SHA256,
        "training_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "training_people": hist.sum(axis=1).tolist(),
        "draws_per_status": 4096,
        "dependency_draws": (hard * 4096).astype(int).tolist(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("held", choices=ARMS.values())
    parser.add_argument("variant", choices=["primary", "challenger"])
    parser.add_argument("seed", type=int, choices=[22, 251])
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    spec = load_formulation()
    check_pypi(spec)
    record = fit(args.held, args.variant, args.seed, spec)
    store(
        ROOT / "fits" / f"{args.held}-{args.variant}-{args.seed}.json",
        record,
        args.write,
    )
