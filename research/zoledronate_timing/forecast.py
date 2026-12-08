"""Freeze calendar-window rankings using only the two scheduled-dose groups."""

import argparse
import hashlib
from itertools import combinations

import numpy as np
import pandas as pd

from events import HERE, TRIGGERS, table

STEPS = (750, 1500, 3000)
OFFSETS = (-0.5, 0, 0.5)
BINS = np.arange(1, 5) * 6


def bins(month, offset):
    return np.searchsorted(BINS + offset, month, side="right")


def mass(month, offset):
    return np.bincount(bins(month, offset), minlength=5) / len(month)


def winners(p, k):
    sets = list(combinations(range(5), k))
    values = np.array([sum(p[i] for i in panel) for panel in sets])
    return [
        panel
        for panel, x in zip(sets, values)
        if np.isclose(x, values.max(), atol=1e-12, rtol=0)
    ]


def encode(panel):
    return "-".join(str(i + 1) for i in panel)


def forecasts(write):
    path = HERE / "source_events.csv"
    tr = pd.read_csv(path).query("status=='repeat'")
    hist = {c: tr[tr.trigger == c].month_from_baseline.to_numpy() for c in TRIGGERS}
    weights = {c: len(v) / len(tr) for c, v in hist.items()}
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    cached = {}
    for c, v in hist.items():
        assert len(v) > 0
        if len(v) == 1:
            continue
        for method in ["primary", "challenger"]:
            for seed in [22, 251]:
                with np.load(HERE / "weights" / f"{c}-{method}-{seed}.npz") as f:
                    assert str(f["input_sha256"]) == digest and str(f["trigger"]) == c
                    for step in STEPS:
                        cached[c, method, str(seed), step] = (
                            f[f"draws_{step}"].astype(float).ravel() * f["sd"]
                            + f["mean"]
                        )
    rows = []
    plans = []
    for offset in OFFSETS:
        distributions = {
            ("empirical", "source", 0): {c: mass(v, offset) for c, v in hist.items()}
        }
        for method in ["primary", "challenger"]:
            for step in STEPS:
                for seed in ["22", "251"]:
                    distributions[method, seed, step] = {
                        c: mass(cached.get((c, method, seed, step), hist[c]), offset)
                        for c in TRIGGERS
                    }
                distributions[method, "ensemble", step] = {
                    c: (
                        distributions[method, "22", step][c]
                        + distributions[method, "251", step][c]
                    )
                    / 2
                    for c in TRIGGERS
                }
        distributions["all_repeats", "source", 0] = {
            c: mass(tr.month_from_baseline.to_numpy(), offset) for c in TRIGGERS
        }
        distributions["uniform", "fixed", 0] = {c: np.full(5, 0.2) for c in TRIGGERS}
        for group, p in distributions.items():
            all_events = sum(weights[c] * p[c] for c in TRIGGERS)
            for name, arr in {**p, "any": all_events}.items():
                assert np.isclose(arr.sum(), 1)
                rows.append((*group, offset, name, *arr))
            for k in [1, 2, 5]:
                top = winners(p["density"], k)
                plans.append(
                    (
                        *group,
                        offset,
                        k,
                        "random" if group[0] == "uniform" else encode(top[0]),
                        ";".join(map(encode, top)),
                    )
                )
        for k in [1, 2, 5]:
            for name, panel in [
                ("earliest", tuple(range(k))),
                ("latest", tuple(range(5 - k, 5))),
            ]:
                plans.append(
                    (name, "fixed", 0, offset, k, encode(panel), encode(panel))
                )
        plans.append(("ctx_only", "fixed", 0, offset, 0, "none", "none"))
    table(
        pd.DataFrame(
            rows,
            columns=[
                "method",
                "seed",
                "updates",
                "offset",
                "trigger",
                *[f"w{i}" for i in range(1, 6)],
            ],
        ),
        "window_probabilities.csv",
        write,
    )
    table(
        pd.DataFrame(
            plans,
            columns=[
                "method",
                "seed",
                "updates",
                "offset",
                "budget",
                "chosen",
                "tied_optima",
            ],
        ),
        "frozen_windows.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    forecasts(p.parse_args().write)
