"""FAB visit distributions and their three mutually exclusive healing states."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text())


def record(name, data, write):
    if write:
        (ROOT / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    elif load(name) != data:
        raise ValueError(f"Result differs from {name}")


def states(visit):
    if sum(visit["cortices"]) != visit["assessed"]:
        raise ValueError("Complete cortical assessments required")
    high = sum(visit["cortices"][3:])
    counts = [visit["assessed"] - high, high - visit["union"], visit["union"]]
    if min(counts) < 0:
        raise ValueError("Inconsistent healing states")
    return counts
