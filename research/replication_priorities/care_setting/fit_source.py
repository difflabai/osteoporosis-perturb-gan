"""Fit the one-year MORE fracture counts with the same verified ALZ formulation."""

import argparse
import sys
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import read, table
from train import fit, load_formulation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    spec = load_formulation()
    source = read(ROOT / "development.csv")
    arms = [r["arm"] for r in source]
    totals = np.asarray([int(r["evaluable"]) for r in source])
    events = np.asarray([int(r["events"]) for r in source])
    if (
        arms != ["active", "comparator"]
        or not ((events >= 0) & (events <= totals) & (totals >= 2)).all()
    ):
        raise ValueError("Expected one valid count for each randomized arm")
    torch.set_num_threads(1)
    rows = []
    for setting in spec["variants"]:
        for seed in spec["seeds"]:
            hard, soft = fit(spec, setting, seed, totals, events)
            for arm, h, s in zip(arms, hard, soft, strict=True):
                rows.append([setting, seed, arm, h, f"{s:.10f}"])
    table(
        ROOT / "draws.csv",
        ["setting", "seed", "arm", "hard", "continuous"],
        rows,
        args.write,
    )


if __name__ == "__main__":
    main()
