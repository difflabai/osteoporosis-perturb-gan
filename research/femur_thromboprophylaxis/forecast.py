"""Freeze all source-arm probability forecasts before reading fracture outcomes."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def forecast(complement=False):
    data_name = "complement.csv" if complement else "development.csv"
    directory = ROOT / ("complement_weights" if complement else "weights")
    with (ROOT / data_name).open() as stream:
        records = list(csv.DictReader(stream))
    forecasts = {}
    for outcome in dict.fromkeys(r["outcome"] for r in records):
        rows = [r for r in records if r["outcome"] == outcome]
        assert [r["arm"] for r in rows] == ["aspirin", "lmwh"]
        digest = hashlib.sha256(
            json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        events = np.array([int(r["events"]) for r in rows])
        totals = np.array([int(r["total"]) for r in rows])
        estimates = {
            "source": (events / totals).tolist(),
            "pooled": [float(events.sum() / totals.sum())] * 2,
        }
        for variant in ("primary", "challenger"):
            values = {}
            for seed in (22, 251):
                with np.load(directory / f"{outcome}-{variant}-{seed}.npz") as w:
                    assert str(w["source_sha256"]) == digest
                    assert np.array_equal(
                        w["hard_3000"], (w["draws"] > 0).mean(axis=(1, 2))
                    )
                    for step in (750, 1500, 3000):
                        for readout in ("hard", "soft"):
                            key = f"{variant}_{readout}_{step}"
                            values.setdefault(key, []).append(w[f"{readout}_{step}"])
            estimates.update(
                {k: np.mean(v, axis=0).tolist() for k, v in values.items()}
            )
        forecasts[outcome] = estimates
    return forecasts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--complement", action="store_true")
    args = parser.parse_args()
    text = (
        json.dumps(forecast(args.complement), indent=2, sort_keys=True, allow_nan=False)
        + "\n"
    )
    dst = ROOT / ("complement_forecasts.json" if args.complement else "forecasts.json")
    if args.write:
        dst.write_text(text)
    else:
        assert dst.read_text() == text
    print("Verified the training-arm forecasts.")
