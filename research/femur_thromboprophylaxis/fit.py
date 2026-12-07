"""Fit one 90-day outcome in the CRISTAL elective arthroplasty trial."""

import argparse
import csv
import hashlib
import json
import sys
from importlib.metadata import version
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    SPEC_FILE,
    NormalNoiseManipulator,
    check_pypi,
    fit,
    readouts,
)


OUTCOMES = ("death", "pe", "proximal_dvt", "distal_dvt", "bleeding", "any_dvt")


def run(outcome, variant, seed, write, complement=False):
    spec = json.loads(SPEC_FILE.read_text())
    if hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() != ALZ_SPEC_SHA256:
        raise ValueError("ALZ reference formulation mismatch")
    if version("particlegan") != spec["release"]:
        raise ValueError("Installed release differs from ALZ")
    check_pypi(spec)
    data_name = "complement.csv" if complement else "development.csv"
    with (ROOT / data_name).open() as stream:
        rows = [r for r in csv.DictReader(stream) if r["outcome"] == outcome]
    totals = np.array([int(r["total"]) for r in rows])
    events = np.array([int(r["events"]) for r in rows])
    assert [r["arm"] for r in rows] == ["aspirin", "lmwh"]
    assert ((events > 0) & (events < totals)).all()
    training_input = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
    weights = {
        "source_sha256": np.array(hashlib.sha256(training_input).hexdigest()),
    }

    def capture(step, model):
        if step not in (750, 1500, spec["updates"]):
            return
        weights[f"hard_{step}"], weights[f"soft_{step}"] = readouts(
            model, len(totals), seed, spec
        )
        if step != spec["updates"]:
            return
        for part, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for key, value in module.state_dict().items():
                weights[f"{part}.{key}"] = (
                    value.detach().cpu().numpy().copy()
                    if torch.is_tensor(value)
                    else np.asarray(json.dumps(value, sort_keys=True))
                )
        (noise,) = [
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        ]
        sigma = noise.sigma
        noise.sigma = spec["draw_jitter"]
        try:
            weights["draws"] = np.stack(
                [model.sample(i, 4096, seed=8003 + seed) for i in range(len(totals))]
            )
        finally:
            noise.sigma = sigma

    rates, _ = fit(
        spec,
        variant,
        seed,
        totals,
        events,
        after_step=capture,
    )
    assert np.array_equal(rates, (weights["draws"] > 0).mean(axis=(1, 2)))
    directory = ROOT / ("complement_weights" if complement else "weights")
    archive = directory / f"{outcome}-{variant}-{seed}.npz"
    if write:
        archive.parent.mkdir(exist_ok=True)
        np.savez_compressed(archive, **weights)
    else:
        with np.load(archive, allow_pickle=False) as saved:
            if set(weights) != set(saved.files) or any(
                not np.array_equal(v, saved[k]) for k, v in weights.items()
            ):
                raise ValueError(f"Refit differs at {archive.name}")
    print(
        outcome,
        variant,
        seed,
        "saved" if write else "verified",
        rates.tolist(),
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("outcome", choices=OUTCOMES)
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    p.add_argument(
        "--complement",
        action="store_true",
        help="Train on the other PREVENT CLOT participants",
    )
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))
