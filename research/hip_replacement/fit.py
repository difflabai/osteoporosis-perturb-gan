"""Train the fixed ALZ formulation on Scottish event counts and retain each draw."""

import argparse
import hashlib
import json
import sys

import numpy as np
import torch
from source import ROOT, record

sys.path.insert(0, str(ROOT.parent / "replication_priorities/risk_readout"))
from train import (
    ALZ_SPEC_SHA256,
    NormalNoiseManipulator,
    check_pypi,
    fit,
    load_formulation,
)


def run(multiplier, variant, seed, write):
    spec = load_formulation()
    check_pypi(spec)
    source = ROOT / "scottish.json"
    cohort = json.loads(source.read_text())
    events = np.array(list(cohort["counts"].values())).ravel()
    n = np.tile(cohort["n"], len(cohort["counts"]))
    weights = {}

    def capture(step, model):
        if step != spec["updates"]:
            return
        for part, module in [
            ("generator", model.G),
            ("critic", model.D),
            ("prior", model.prior),
        ]:
            for k, v in module.state_dict().items():
                weights[f"{part}.{k}"] = (
                    v.detach().cpu().numpy().copy()
                    if torch.is_tensor(v)
                    else np.asarray(json.dumps(v, sort_keys=True))
                )
        (noise,) = [
            m for m in model.prior.modules() if isinstance(m, NormalNoiseManipulator)
        ]
        original = noise.sigma
        noise.sigma = spec["draw_jitter"]
        try:
            weights["draws"] = np.stack(
                [model.sample(i, 4096, seed=8003 + seed) for i in range(len(n))]
            )
        finally:
            noise.sigma = original

    rate, _ = fit(
        spec,
        variant,
        seed,
        n + (multiplier - 1) * events,
        multiplier * events,
        after_step=capture,
    )
    assert np.array_equal(rate, (weights["draws"] > 0).mean(axis=(1, 2)))
    risk = rate / (multiplier - (multiplier - 1) * rate)
    name = f"{multiplier}-{variant}-{seed}"
    checkpoint = ROOT / "weights" / (name + ".npz")
    if write:
        checkpoint.parent.mkdir(exist_ok=True)
        np.savez_compressed(checkpoint, **weights)
    else:
        with np.load(checkpoint, allow_pickle=False) as old:
            if set(weights) != set(old.files) or any(
                not np.array_equal(v, old[k]) for k, v in weights.items()
            ):
                raise ValueError(f"Weights or draws differ at {name}")
    record(
        f"fits/{name}.json",
        {
            "event_multiplier": multiplier,
            "variant": variant,
            "seed": seed,
            "conditions": [
                [e, arm] for e in cohort["counts"] for arm in cohort["arms"]
            ],
            "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "formulation_sha256": ALZ_SPEC_SHA256,
            "release": spec["release"],
            "updates": spec["updates"],
            "hard_positive_draws": (rate * 4096).astype(int).tolist(),
            "risk": risk.tolist(),
        },
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("multiplier", type=int, choices=[1, 4])
    p.add_argument("variant", choices=["primary", "challenger"])
    p.add_argument("seed", type=int, choices=[22, 251])
    p.add_argument("--write", action="store_true")
    torch.set_num_threads(1)
    run(**vars(p.parse_args()))
