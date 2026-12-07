"""Fit fall counts in two obstacle-clearance strata using the other randomized arms."""

import argparse
import hashlib
import json
import sys

import numpy as np
import torch
from source import ARMS, ROOT, archive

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
    data = json.loads(path.read_text())
    if data["held_arm"] != held:
        raise ValueError("Wrong training archive")
    groups = [
        np.repeat([n for n, count in hist], [count for n, count in hist])
        for hist in data["fall_counts_missed_then_perfect"]
    ]
    sizes = [len(v) for v in groups]
    if len(groups) != 2 or min(sizes) < 2:
        raise ValueError("Insufficient training participants")
    scores = np.tanh(np.concatenate(groups) - 0.5)
    labels = np.repeat(np.arange(2), sizes)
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
        "training_people": sizes,
        "draws_per_status": 4096,
        "fall_draws": (hard * 4096).astype(int).tolist(),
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
    archive(
        ROOT / "fits" / f"{args.held}-{args.variant}-{args.seed}.json",
        record,
        args.write,
    )
