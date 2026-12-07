"""Freeze source-only three-state forecasts before scoring FOCUS."""

import argparse
import hashlib

import numpy as np
from study import ROOT, counts, decode, load, save


def forecast():
    table = counts(load("pilot"))

    def normalize(x):
        return x / x.sum(axis=1, keepdims=True)

    out = {
        "empirical": normalize(table).tolist(),
        "half_count": normalize(table + 0.5).tolist(),
        "pooled": np.tile(table.sum(axis=0) / table.sum(), (2, 1)).tolist(),
    }
    for i, name in [(0, "missing_walks"), (1, "missing_dependent")]:
        full = table.copy()
        full[1, i] += 1
        out[name] = normalize(full).tolist()
    digest = hashlib.sha256((ROOT / "pilot.json").read_bytes()).hexdigest()
    for variant in ["primary", "challenger"]:
        by_step = {step: [] for step in (750, 1500, 3000)}
        for seed in (22, 251):
            with np.load(ROOT / "weights" / f"{variant}-{seed}.npz") as f:
                if f["source_sha256"].item() != digest or not np.array_equal(
                    decode(f["draws"]), f["rates_3000"]
                ):
                    raise ValueError("Archive does not match the pilot source or draws")
                for step, rates in by_step.items():
                    rates.append(f[f"rates_{step}"])
        for step, values in by_step.items():
            out[f"{variant}_{step}"] = np.mean(values, axis=0).tolist()
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save("forecasts", forecast(), p.parse_args().write)
