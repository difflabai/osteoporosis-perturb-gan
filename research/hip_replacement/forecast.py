"""Combine the two frozen seeds and compute source-only comparator forecasts."""

import argparse
import json

import numpy as np
from source import ROOT, record


def forecasts():
    s = json.loads((ROOT / "scottish.json").read_text())
    n = np.asarray(s["n"])
    counts = np.asarray(list(s["counts"].values()))
    methods = {
        "source_arm": counts / n,
        "source_pooled": np.repeat((counts.sum(axis=1) / n.sum())[:, None], 2, axis=1),
    }
    for m in (1, 4):
        for variant in ("primary", "challenger"):
            runs = [
                json.loads((ROOT / f"fits/{m}-{variant}-{seed}.json").read_text())
                for seed in (22, 251)
            ]
            methods[f"{variant}_x{m}"] = np.mean(
                [r["risk"] for r in runs], axis=0
            ).reshape(-1, 2)
    return {
        k: dict(zip(s["counts"], v.tolist(), strict=True)) for k, v in methods.items()
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record("forecasts.json", forecasts(), p.parse_args().write)
