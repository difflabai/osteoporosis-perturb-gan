"""Fit the original ALZ models on published Colorado dosing interval counts."""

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
from train import NormalNoiseManipulator, check_pypi, fit, load_formulation, readouts


def run(variant, seed, write):
    spec = load_formulation()
    check_pypi(spec)
    source = ROOT / "source.csv"
    with source.open() as stream:
        rows = list(csv.DictReader(stream))
    assert [r["period"] for r in rows] == ["pre", "post"]
    archive = {
        "source_sha256": np.array(hashlib.sha256(source.read_bytes()).hexdigest())
    }

    def capture(step, model):
        if step not in (750, 1500, spec["updates"]):
            return
        hard, continuous = readouts(model, 2, seed, spec)
        archive[f"hard_{step}"] = hard
        archive[f"continuous_{step}"] = continuous
        if step != spec["updates"]:
            return
        for name, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in module.state_dict().items():
                archive[f"{name}.{k}"] = (
                    v.detach().cpu().numpy()
                    if torch.is_tensor(v)
                    else np.array(json.dumps(v, sort_keys=True))
                )
        (noise,) = [
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        ]
        sigma = noise.sigma
        noise.sigma = spec["draw_jitter"]
        try:
            archive["draws"] = np.stack(
                [model.sample(i, 4096, seed=8003 + seed) for i in range(2)]
            )
        finally:
            noise.sigma = sigma

    hard, _ = fit(
        spec,
        variant,
        seed,
        np.array([int(r["intervals"]) for r in rows]),
        np.array([int(r["late"]) for r in rows]),
        after_step=capture,
    )
    np.testing.assert_array_equal(hard, (archive["draws"] > 0).mean(axis=(1, 2)))
    file = ROOT / "weights" / f"{variant}-{seed}.npz"
    if write:
        file.parent.mkdir(exist_ok=True)
        np.savez_compressed(file, **archive)
    else:
        with np.load(file, allow_pickle=False) as saved:
            assert set(saved.files) == set(archive)
            for name, value in archive.items():
                np.testing.assert_array_equal(saved[name], value)
    print(variant, seed, hard.tolist(), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("variant", choices=("primary", "challenger"))
    p.add_argument("seed", type=int, choices=(22, 251))
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))
