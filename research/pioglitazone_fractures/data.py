"""Source and forecast records for fracture risk in two separate populations."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
STUDIES = ("proactive", "iris")
CONDITIONS = ("men_placebo", "men_drug", "women_placebo", "women_drug")


def record(path, value, write):
    content = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"Stored record differs in {path.name}")


def read_source(study):
    raw = (ROOT / "sources" / f"{study}.json").read_bytes()
    values = json.loads(raw)
    if values["study"] != study or tuple(values["conditions"]) != CONDITIONS:
        raise ValueError("Source conditions differ")
    risks = np.array(values["risk"])
    if risks.shape != (4,) or not np.all((0 <= risks) & (risks <= 1)):
        raise ValueError("Invalid probabilities")
    return risks, hashlib.sha256(raw).hexdigest()


def training_data(held):
    if held not in STUDIES:
        raise ValueError("Unknown held trial")
    (source,) = [s for s in STUDIES if s != held]
    risks, sha = read_source(source)
    total = np.full(len(CONDITIONS), 10000)
    return total, np.rint(total * risks).astype(int), {source: sha}
