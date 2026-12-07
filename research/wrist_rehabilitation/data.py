"""Patient records, fixed folds and prediction inputs from the public trial workbook."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
PATIENTS = ROOT / "participants.csv"
FOLDS = range(5)
ARMS = ("conventional", "added_ckc")


def rows():
    with PATIENTS.open() as f:
        data = list(csv.DictReader(f))
    if len(data) != 40 or len({r["record"] for r in data}) != 40:
        raise ValueError("Expected 40 distinct study records")
    return data


def fold_data(fold):
    training, held = [], []
    for r in rows():
        a = ARMS.index(r["arm"])
        x = float(r["dash_before"])
        if int(r["fold"]) == fold:
            held.append((r["record"], x, a))
        else:
            training.append((r["record"], x, float(r["dash_after"]), a))
    labels = np.array([r[3] for r in training])
    if not np.array_equal(np.bincount(labels), [16, 16]) or len(held) != 8:
        raise ValueError("Unexpected trial split")
    digest = hashlib.sha256(json.dumps(training).encode()).hexdigest()
    return np.array([r[1:3] for r in training]), labels, held, digest


def record(path, obj, write):
    text = json.dumps(obj, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)
    elif path.read_text() != text:
        raise ValueError(f"Replay differs at {path.name}")
