"""Fit the conditional fall-count distribution to the 2005 community trial."""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    check_pypi,
    load_formulation,
    seeded_cpu_rng,
)


def source():
    with (ROOT / "development.csv").open() as stream:
        return list(csv.DictReader(stream))


def probabilities(draws):
    cats = np.digitize(draws[:, :, 0], [-2 / 3, 0.0, 2 / 3])
    return np.stack([(cats == j).mean(axis=1) for j in range(4)], axis=1)


def run(variant, seed, write):
    spec = load_formulation()
    check_pypi(spec)
    groups = source()
    assert [r["arm"] for r in groups] == ["tai_chi", "stretch"]
    counts = np.array(
        [
            [int(row[col]) for col in ("zero", "one", "two", "three_plus")]
            for row in groups
        ]
    )
    totals = np.array([int(r["assessed"]) for r in groups])
    assert np.array_equal(counts.sum(axis=1), totals)
    values = [-1.0, -1 / 3, 1 / 3, 1.0]
    obs = np.repeat(np.tile(values, len(groups)), counts.flatten())[:, None]
    labels = np.repeat(np.arange(len(groups)), totals)
    config = spec["variants"][variant].copy()
    lr = config.pop("lr")
    settings = TrainingSettings(**spec["settings"], **config)
    saved = {
        "source_hash": np.array(
            hashlib.sha256((ROOT / "development.csv").read_bytes()).hexdigest()
        )
    }

    with seeded_cpu_rng(seed):
        model = ConditionalPGAN(
            1,
            len(groups),
            seed,
            recipe_name=spec["recipe"],
            learning_rate=lr,
            settings=settings,
        )

        def capture(step):
            if step not in (750, 1500, spec["updates"]):
                return
            (noise,) = [
                m
                for m in model.prior.modules()
                if isinstance(m, NormalNoiseManipulator)
            ]
            original = noise.sigma
            noise.sigma = spec["draw_jitter"]
            try:
                draws = np.stack(
                    [
                        model.sample(i, 4096, seed=8003 + seed)
                        for i in range(len(groups))
                    ]
                )
            finally:
                noise.sigma = original
            saved[f"prob_{step}"] = probabilities(draws)
            if step == spec["updates"]:
                saved["draws"] = draws

        model.fit(
            obs, labels, spec["updates"], min_condition_rows=2, after_step=capture
        )
        assert model.trainer.completed_steps == spec["updates"]
        for part, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for key, value in module.state_dict().items():
                saved[f"{part}.{key}"] = (
                    value.detach().cpu().numpy().copy()
                    if torch.is_tensor(value)
                    else np.array(json.dumps(value, sort_keys=True))
                )
    file = ROOT / "weights" / f"{variant}-{seed}.npz"
    if write:
        file.parent.mkdir(exist_ok=True)
        np.savez_compressed(file, **saved)
    else:
        with np.load(file, allow_pickle=False) as w:
            assert set(w.files) == set(saved)
            for key, value in saved.items():
                np.testing.assert_array_equal(w[key], value)
    print(variant, seed, saved["prob_3000"].tolist(), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("variant", choices=("primary", "challenger"))
    p.add_argument("seed", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))
