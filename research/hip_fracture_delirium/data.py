"""Read a single trial's published acute delirium counts in a fixed condition order."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
TRIALS = ("boston", "oslo")
CONDITIONS = [(d, a) for d in ("no", "yes") for a in ("usual", "geriatric")]


def trial_data(trial):
    path = ROOT / "sources" / f"{trial}.csv"
    with path.open() as src:
        rows = list(csv.DictReader(src))
    if [(r["dementia"], r["service"]) for r in rows] != CONDITIONS:
        raise ValueError(f"Wrong condition order in {path.name}")
    totals = np.array([int(r["assessed"]) for r in rows])
    events = np.array([int(r["delirium"]) for r in rows])
    if (totals < 2).any() or (events < 0).any() or (events > totals).any():
        raise ValueError(f"Invalid counts in {path.name}")
    return totals, events, hashlib.sha256(path.read_bytes()).hexdigest()


def record(path, obj, write):
    text = json.dumps(obj, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)
    elif path.read_text() != text:
        raise ValueError(f"Output differs from {path.name}")
