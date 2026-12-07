"""Train released ALZ settings on AFF case-versus-person-time odds by exposure duration."""

import argparse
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


def run(encoding, variant, seed, write):
    spec = json.loads(SPEC_FILE.read_text())
    if hashlib.sha256(SPEC_FILE.read_bytes()).hexdigest() != ALZ_SPEC_SHA256:
        raise ValueError("ALZ reference formulation mismatch")
    if version("particlegan") != spec["release"]:
        raise ValueError("Installed release differs from ALZ")
    check_pypi(spec)
    source_file = ROOT / "development.json"
    source = json.loads(source_file.read_text())
    cases = np.asarray(source["cases"])
    time = cases * 100_000 / np.asarray(source["crude"])
    factor = time.sum() / cases.sum() if encoding == "enriched" else 1.0
    # Two reference masses sampled by the ALZ categorical trainer. Replication
    # of cases approximates weighting and adds no person-time or clinical events.
    events = np.rint(cases * factor).astype(int)
    totals = np.rint(time).astype(int) + events
    weights = {
        "source_sha256": np.array(hashlib.sha256(source_file.read_bytes()).hexdigest())
    }

    weights["enrichment_factor"] = np.array(factor)
    weights["reference_mass"] = totals - events
    weights["case_mass"] = events

    def capture(step, model):
        if step not in (750, 1500, spec["updates"]):
            return
        if step != spec["updates"]:
            weights[f"risk_{step}"] = readouts(model, len(totals), seed, spec)[0]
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
    archive = ROOT / "weights" / f"{encoding}-{variant}-{seed}.npz"
    if write:
        archive.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(archive, **weights)
    else:
        with np.load(archive, allow_pickle=False) as saved:
            if set(weights) != set(saved.files) or any(
                not np.array_equal(v, saved[k]) for k, v in weights.items()
            ):
                raise ValueError(f"Refit differs at {archive.name}")
    print(encoding, variant, seed, rates.tolist(), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("encoding", choices=["direct", "enriched"])
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))
