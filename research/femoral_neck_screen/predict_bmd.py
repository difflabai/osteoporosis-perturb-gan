"""Freeze baseline-only scan priorities, direct BMD predictions and the OST cutoff."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from data import CUT, FEATURES, HERE, development, ost, participants, save
from sklearn.linear_model import LogisticRegression, Ridge

STEPS = (750, 1500, 3000)
BASE = ["uniform", "age", "bmi", "ost", "ridge_density", "logistic"]
PRIMARY = "primary_prob_3000"


def conditional(draws, points, mean, sd):
    x = draws[:, :-1].astype(float)
    bmd = draws[:, -1].astype(float) * sd[-1] + mean[-1]
    readout = np.column_stack((bmd <= CUT, bmd))
    out = []
    for point in points:
        d = ((x - point) ** 2).sum(axis=1)
        edge = np.partition(d, 127)[127]
        near, tied = d < edge, d == edge
        out.append(
            (
                readout[near].sum(axis=0)
                + (128 - near.sum()) * readout[tied].mean(axis=0)
            )
            / 128
        )
    return np.array(out)


def predict(cache, write):
    people, bmd, measured, raw, digest = development(cache)
    target = participants(cache, "H")
    assert not set(people.index) & set(target.index)
    out = pd.DataFrame(index=target.index)
    out["uniform"] = 0.0
    out["age"] = target.Age
    out["bmi"] = -target.BMI
    out["ost"] = -ost(target)
    # Include everyone at the last integer OST threshold.
    src_score = ost(people)
    cutoff = next(
        c
        for c in sorted(src_score.unique())
        if (bmd.le(CUT) & src_score.le(c)).sum() >= 0.8 * bmd.le(CUT).sum()
    )
    keep = src_score.le(cutoff)
    save(
        pd.DataFrame(
            [
                {
                    "cutoff": cutoff,
                    "eligible": len(people),
                    "selected": keep.sum(),
                    "measured": bmd.notna().sum(),
                    "observed_total": bmd.le(CUT).sum(),
                    "observed_selected": (bmd.le(CUT) & keep).sum(),
                    "unknown_selected": bmd[keep].isna().sum(),
                }
            ]
        ),
        "development_cutoff.csv",
        write,
    )
    out["cutoff_selected"] = ost(target).le(cutoff).astype(int)
    mean, sd = raw.mean(axis=0), raw.std(axis=0)
    x = (raw[:, :-1] - mean[:-1]) / sd[:-1]
    pts = (target[FEATURES].to_numpy() - mean[:-1]) / sd[:-1]
    y = raw[:, -1]
    out["source_mean_bmd"] = y.mean()
    out["source_prevalence"] = (y <= CUT).mean()
    out["ridge_bmd"] = Ridge(alpha=1).fit(x, y).predict(pts)
    out["ridge_density"] = -out.ridge_bmd
    out["logistic"] = (
        LogisticRegression(C=1, max_iter=1000, tol=1e-10)
        .fit(x, y <= CUT)
        .predict_proba(pts)[:, 1]
    )
    detail = []
    for setting in ("primary", "challenger"):
        for step in STEPS:
            seeds = []
            for seed in (22, 251):
                with np.load(HERE / "weights" / f"{setting}-{seed}.npz") as a:
                    assert a["input_sha256"].item() == digest
                    np.testing.assert_array_equal(a["train_ids"], measured.index)
                    np.testing.assert_array_equal(a["mean"], mean)
                    draws = a[f"draws_{step}"]
                    bmd_draws = draws[:, -1].astype(float) * sd[-1] + mean[-1]
                    val = conditional(draws, pts, mean, sd)
                    seeds.append(val)
                    detail.append(
                        {
                            "setting": setting,
                            "step": step,
                            "seed": seed,
                            "draws": len(draws),
                            "low_draws": (bmd_draws <= CUT).sum(),
                            "min_bmd": bmd_draws.min(),
                            "max_bmd": bmd_draws.max(),
                            "min_prob": val[:, 0].min(),
                            "max_prob": val[:, 0].max(),
                        }
                    )
            vals = np.mean(seeds, axis=0)
            out[f"{setting}_prob_{step}"] = vals[:, 0]
            out[f"{setting}_bmd_{step}"] = vals[:, 1]
    assert not out.isna().any().any()
    save(out.reset_index(), "forecasts.csv", write)
    save(pd.DataFrame(detail), "draw_diagnostics.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    predict(a.cache, a.write)
