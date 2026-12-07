"""Shared input and output handling for the transfusion study."""

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ("liberal", "restrictive")
STATES = ("walking", "dependent", "dead")


def load(name):
    return json.loads((ROOT / f"{name}.json").read_text())


def save(name, value, write):
    path = ROOT / f"{name}.json"
    serialized = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.write_text(serialized)
    elif path.read_text() != serialized:
        raise ValueError(f"Replay differs for {name}")


def counts(records):
    return np.array([[records[a][s] for s in STATES] for a in ARMS])


def decode(draws):
    return np.stack(
        [
            (draws < -0.5).mean(axis=(1, 2)),
            ((draws >= -0.5) & (draws < 0.5)).mean(axis=(1, 2)),
            (draws >= 0.5).mean(axis=(1, 2)),
        ],
        axis=1,
    )
