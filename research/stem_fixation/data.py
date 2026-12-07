"""One-year event counts from the earlier fixation trials."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
CONDITIONS = ("cemented", "uncemented")
SOURCES = {"both": ("figved", "parker"), "norway": ("figved",)}
SAMPLING = {"ordinary": 1, "enriched": 8}


def counts(cohort):
    totals = np.zeros(len(CONDITIONS), dtype=int)
    events = np.zeros_like(totals)
    digests = {}
    for name in SOURCES[cohort]:
        raw = (ROOT / "sources" / f"{name}.json").read_bytes()
        study = json.loads(raw)
        n, k = (np.asarray(study[key]) for key in ("denominator", "fractures"))
        if (
            study["study"] != name
            or study["arms"] != list(CONDITIONS)
            or n.shape != totals.shape
            or k.shape != n.shape
            or n.dtype.kind not in "iu"
            or k.dtype.kind not in "iu"
            or np.any((k < 0) | (k > n))
            or np.any(n < 2)
        ):
            raise ValueError(f"Invalid source counts for {name}")
        totals += n
        events += k
        digests[name] = hashlib.sha256(raw).hexdigest()
    return totals, events, digests


def record(path, data, write):
    text = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)
    elif path.read_text() != text:
        raise ValueError(f"Replay differs at {path.name}")
