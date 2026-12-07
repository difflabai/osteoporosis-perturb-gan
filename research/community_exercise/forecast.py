"""Freeze ordinal fall-count forecasts for tai chi and stretching, in that order."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def freeze():
    source = ROOT / "development.csv"
    with source.open() as f:
        rows = list(csv.DictReader(f))
    counts = np.array(
        [[int(r[k]) for k in ("zero", "one", "two", "three_plus")] for r in rows]
    )
    observed = counts / counts.sum(axis=1, keepdims=True)
    pooled = np.tile(counts.sum(axis=0) / counts.sum(), (2, 1))
    models = {
        "observed": observed,
        "pooled": pooled,
        "half_shrinkage": (observed + pooled) / 2,
    }
    curves = {}
    for variant in ("primary", "challenger"):
        final = []
        for seed in (22, 251):
            key = f"{variant}-{seed}"
            with np.load(ROOT / "weights" / f"{key}.npz") as data:
                assert (
                    str(data["source_hash"])
                    == hashlib.sha256(source.read_bytes()).hexdigest()
                )
                bins = np.digitize(data["draws"][:, :, 0], [-2 / 3, 0, 2 / 3])
                probabilities = np.stack(
                    [(bins == j).mean(axis=1) for j in range(4)], axis=1
                )
                np.testing.assert_array_equal(probabilities, data["prob_3000"])
                curves[key] = {
                    str(i): data[f"prob_{i}"].tolist() for i in (750, 1500, 3000)
                }
                final.append(probabilities)
        models[variant] = np.mean(final, axis=0)
    return {
        "arms": [r["arm"] for r in rows],
        "counts": ["zero", "one", "two", "three_plus"],
        "probabilities": {k: v.tolist() for k, v in models.items()},
        "curves": curves,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    path = ROOT / "forecasts.json"
    args = parser.parse_args()
    result = json.dumps(freeze(), indent=2, allow_nan=False) + "\n"
    if args.write:
        path.write_text(result)
    else:
        assert path.read_text() == result
