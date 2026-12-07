"""Freeze the RESULT-Hip predictions and score future compatible trial counts."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from score import risk_difference
from study import ARMS, ROOT, load, save

ENDPOINTS = ("death30", "transfused")


def forecasts():
    source = load("focus_training")
    x = np.array([source[k] for k in ENDPOINTS])
    k, n = x[:, :, 0], x[:, :, 1]
    uk = load("uk_reference")
    reference = np.array(uk["feasibility_received"])
    out = {
        "empirical": (k / n).tolist(),
        "half_count": ((k + 0.5) / (n + 1)).tolist(),
        "pooled": np.repeat(
            (k.sum(axis=1) / n.sum(axis=1))[:, None], 2, axis=1
        ).tolist(),
        "uk_reference": [
            [uk["planned_mortality"]] * 2,
            (reference[:, 0] / reference[:, 1]).tolist(),
        ],
    }
    digest = hashlib.sha256((ROOT / "focus_training.json").read_bytes()).hexdigest()
    for variant in ["primary", "challenger"]:
        rates = {step: [] for step in (750, 1500, 3000)}
        for seed in (22, 251):
            with np.load(ROOT / "result_hip_weights" / f"{variant}-{seed}.npz") as f:
                if digest != f["source_sha256"].item() or not np.array_equal(
                    (f["draws"] > 0).mean(axis=(1, 2)), f["rates_3000"]
                ):
                    raise ValueError("Future forecast archive mismatch")
                for step, values in rates.items():
                    values.append(f[f"rates_{step}"].reshape(2, 2))
        for step, values in rates.items():
            out[f"{variant}_{step}"] = np.mean(values, axis=0).tolist()
    return out


def evaluate(target, frozen):
    if target.get("trial") != "ISRCTN28818784":
        raise ValueError("Expected RESULT-Hip")
    scored = {}
    for i, endpoint in enumerate(ENDPOINTS):
        if endpoint not in target:
            continue
        pairs = np.asarray([target[endpoint][arm] for arm in ARMS])
        if pairs.shape != (2, 2) or pairs.dtype.kind not in "iu":
            raise ValueError("Expected integer [events, assessed] for each arm")
        k, n = pairs.T
        if np.any((k < 0) | (n <= 0) | (k > n)):
            raise ValueError("Invalid event or participant counts")
        obs = risk_difference(pairs)
        methods = {}
        for name, table in frozen.items():
            p = np.asarray(table[i])
            methods[name] = {
                "brier": float((k * (1 - p) ** 2 + (n - k) * p**2).sum() / n.sum()),
                "contrast_error": abs(float(p[0] - p[1]) - obs["difference"]),
            }
        passed = all(
            methods["primary_3000"][metric] < methods[b][metric]
            for metric in ("brier", "contrast_error")
            for b in ("empirical", "pooled", "half_count", "uk_reference")
        )
        scored[endpoint] = {"observed": obs, "methods": methods, "passed": passed}
    return {
        "endpoints": scored,
        "advance": all(r["passed"] for r in scored.values())
        if len(scored) == 2
        else None,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--write", action="store_true", help="write the source-only forecasts"
    )
    p.add_argument(
        "--target", type=Path, help="future compatible clinical counts as JSON"
    )
    a = p.parse_args()
    result = forecasts()
    save("result_hip_forecasts", result, a.write)
    if a.target:
        print(
            json.dumps(
                evaluate(json.loads(a.target.read_text()), result),
                indent=2,
                allow_nan=False,
            )
        )
