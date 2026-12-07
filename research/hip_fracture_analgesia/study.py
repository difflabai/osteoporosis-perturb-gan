"""Training inputs and transformations shared by model and comparators."""

import json

import numpy as np
from source import ROOT

ARMS = ("FICB", "PENG")
SCALE = np.array([5.0, 5.0, 1.0])


def participants():
    return json.loads((ROOT / "participants.json").read_text())


def training(people, fold):
    rows = [p for p in people if p["fold"] != fold]
    ids = [p["row"] for p in rows]
    labels = np.array([ARMS.index(p["arm"]) for p in rows])
    values = np.array(
        [[p["movement_pain"][0], p["movement_pain"][2], p["motor_grade"]] for p in rows]
    )
    return ids, labels, values
