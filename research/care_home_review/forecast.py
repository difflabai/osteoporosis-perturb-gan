"""Freeze level-specific risks using the Ontario derivation counts alone."""

import argparse
import hashlib

import numpy as np
import pandas as pd
from scipy.optimize import root
from scipy.special import expit

from source import HERE, table


def class_mass(mode, group, setting, seed, step, digest):
    name = "conditional" if mode == "conditional" else group
    with np.load(HERE / "weights" / f"{name}-{setting}-{seed}.npz") as state:
        assert str(state["mode"]) == name and str(state["input_sha256"]) == digest
        draws = (
            state[f"draws_{group}_{step}"].astype(float) * state["sd"] + state["mean"]
        )
    bins = np.clip(np.floor(draws + 0.5).astype(int), 1, 8)
    counts = np.bincount(bins, minlength=9)[1:]
    return (counts + 0.5) / (len(draws) + 4)


def forecast(write):
    path = HERE / "development.csv"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    frame = pd.read_csv(path)
    hip, n, level = (
        frame.hip.to_numpy(),
        frame.residents.to_numpy(),
        frame.level.to_numpy(),
    )
    prevalence = hip.sum() / n.sum()
    design = np.column_stack([np.ones(8), level])
    model = root(lambda beta: design.T @ (hip - n * expit(design @ beta)), [-5, 0.3])
    assert model.success
    rows = []

    def add(method, setting, seed, step, probs, rank_by=None):
        rank_by = probs if rank_by is None else rank_by
        for l, p, order in zip(level, probs, rank_by, strict=True):
            rows.append((method, setting, seed, step, l, p, order))

    add("FRS", "baseline", "source", 0, frame.printed_percent / 100, level)
    add("empirical", "baseline", "source", 0, hip / n)
    add("logistic", "baseline", "source", 0, expit(design @ model.x))
    add("uniform", "baseline", "source", 0, np.repeat(prevalence, 8))
    for mode in ["conditional", "separate"]:
        for setting in ["primary", "challenger"]:
            for step in [750, 1500, 3000]:
                probs = []
                for seed in [22, 251]:
                    pos = (
                        class_mass(mode, "hip", setting, seed, step, digest)
                        * prevalence
                    )
                    neg = class_mass(mode, "other", setting, seed, step, digest) * (
                        1 - prevalence
                    )
                    probs.append(pos / (pos + neg))
                    add(mode, setting, str(seed), step, probs[-1])
                add(mode, setting, "ensemble", step, np.mean(probs, axis=0))
    table(
        pd.DataFrame(
            rows,
            columns=["method", "setting", "seed", "step", "level", "risk", "rank_by"],
        ),
        "forecasts.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    forecast(p.parse_args().write)
