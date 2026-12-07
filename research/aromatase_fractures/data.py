"""The two spine BMD strata and the ordered distribution of first fracture times."""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
STRATA = ("normal", "lower")
ARMS = ("placebo", "denosumab")
LEVELS = np.linspace(-1, 1, 4)


def record(path, value, write):
    buf = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(buf)
    elif buf != path.read_text():
        raise ValueError(f"Stored result differs in {path.name}")


def probability_units(risks):
    masses = np.diff([0, *risks, 1])
    if len(masses) != 4 or min(masses) < 0:
        raise ValueError("Invalid cumulative risks")
    raw = 10000 * masses
    units = np.floor(raw).astype(int)
    order = np.argsort(-(raw - units), kind="stable")
    units[order[: 10000 - units.sum()]] += 1
    return units
