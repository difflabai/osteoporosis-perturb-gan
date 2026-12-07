"""Reconstruct calibrated fall counts and fracture probabilities from source fits."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
ARMS = ("routine", "expedited")


def archive(name, data, write):
    content = json.dumps(data, indent=2, allow_nan=False) + "\n"
    if write:
        (ROOT / name).write_text(content)
    elif content != (ROOT / name).read_text():
        raise ValueError(f"Different output for {name}")


def forecasts():
    src = ROOT / "development.csv"
    with src.open() as f:
        rows = list(csv.DictReader(f))
    assert [r["arm"] for r in rows] == list(ARMS)
    n = np.array([int(r["n"]) for r in rows])
    counts = np.array([[int(r[c]) for c in ("zero", "one", "recurrent")] for r in rows])
    fx = np.array([int(r["fracture"]) for r in rows])
    empirical = {
        "falls": counts / n[:, None],
        "fracture": np.column_stack((n - fx, fx)) / n[:, None],
    }
    means = np.array([float(r["mean_falls"]) for r in rows])
    tail = (means * n - counts[:, 1]) / counts[:, 2]
    pooled = (means @ n - counts[:, 1].sum()) / counts[:, 2].sum()
    assert (tail >= 2).all()
    methods = {}
    learning = {}
    for task, raw in empirical.items():
        methods[task] = {
            "empirical": raw.tolist(),
            "equal_risk": np.tile(np.average(raw, axis=0, weights=n), (2, 1)).tolist(),
        }
        for variant in ["primary", "challenger"]:
            ps = []
            for seed in [22, 251]:
                name = f"{task}-{variant}-{seed}"
                with np.load(
                    ROOT / "weights" / (name + ".npz"), allow_pickle=False
                ) as w:
                    assert (
                        str(w["source_hash"])
                        == hashlib.sha256(src.read_bytes()).hexdigest()
                    )
                    draws = w["draws"][:, :, 0]
                    assert draws.shape == (2, 4096)
                    thresholds = [-0.5, 0.5] if task == "falls" else [0.0]
                    bins = np.digitize(draws, thresholds)
                    p = np.stack(
                        [(bins == i).mean(axis=1) for i in range(len(thresholds) + 1)],
                        axis=1,
                    )
                    np.testing.assert_array_equal(p, w["prob_3000"])
                    ps.append(p)
                    learning[name] = {
                        str(k): w[f"prob_{k}"].tolist() for k in (750, 1500, 3000)
                    }
            methods[task][variant] = np.mean(ps, axis=0).tolist()
    ratios = {"null": 1.0, "published_rate_ratio": 0.66}
    for name, v in methods["falls"].items():
        probs = np.array(v)
        for k, t in [("group_tail", tail), ("pooled_tail", pooled), ("two_cap", 2.0)]:
            means = probs[:, 1] + probs[:, 2] * t
            ratios[name + "_" + k] = means[1] / means[0]
    return {
        "arms": ARMS,
        "per_arm_tail_means": tail.tolist(),
        "pooled_tail": pooled,
        "group_probabilities": methods,
        "rate_proxies": ratios,
        "learning": learning,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    archive("forecasts.json", forecasts(), args.write)
