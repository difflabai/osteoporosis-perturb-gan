"""Score the frozen scan order and absolute development cutoff in the older survey."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from data import CUT, HERE, density, ost, participants, save
from predict_bmd import BASE, PRIMARY, STEPS
from score import allocation, coverage


def evaluate(cache, write):
    pts = participants(cache, "H")
    bmd = density(cache, "H", pts)
    pred = pd.read_csv(HERE / "forecasts.csv").set_index("SEQN")
    assert pred.index.equals(pts.index)
    rankings = {key: pred[key] for key in BASE}
    for v in ("primary", "challenger"):
        for step in STEPS:
            rankings[f"{v}_prob_{step}"] = pred[f"{v}_prob_{step}"]
            rankings[f"{v}_mean_{step}"] = -pred[f"{v}_bmd_{step}"]
    saved_cutoff = int(pd.read_csv(HERE / "development_cutoff.csv").cutoff.item())
    eligible = ost(pts).le(saved_cutoff)
    np.testing.assert_array_equal(eligible, pred.cutoff_selected)
    rows = []
    work = []
    accuracy = []
    choices = []
    for scope, ids in [("all", pts.index), ("under_80", pts.index[pts.Age < 80])]:
        y = bmd.loc[ids]
        known = y.notna()
        n = len(ids)
        for cut in (CUT, 0.558):
            events = y.le(cut)
            result = coverage(eligible.loc[ids].to_numpy(float), events, known)
            work.append(
                dict(
                    scope=scope,
                    threshold=cut,
                    cutoff=saved_cutoff,
                    participants=n,
                    measured=known.sum(),
                    slots=eligible.loc[ids].sum(),
                    **result,
                )
            )
            for key, rank in rankings.items():
                for fraction in (0.1, 0.25, 0.5, 1.0):
                    k = int(n * fraction)
                    sel = allocation(rank.loc[ids], k)
                    result = coverage(sel, events, known)
                    rows.append(
                        dict(
                            scope=scope,
                            method=key,
                            threshold=cut,
                            participants=n,
                            measured=known.sum(),
                            slots=k,
                            **result,
                        )
                    )
                    if (
                        scope == "all"
                        and cut == CUT
                        and fraction == 0.25
                        and key in [*BASE, PRIMARY, "primary_mean_3000"]
                    ):
                        choices.extend(
                            {"SEQN": i, "method": key, "prob": p, "density": d}
                            for i, p, d in zip(ids, sel, y)
                        )
        for key in ["source_mean_bmd", "ridge_bmd", "primary_bmd_3000"]:
            dif = pred.loc[ids[known], key] - y[known]
            accuracy.append(
                {
                    "scope": scope,
                    "method": key,
                    "metric": "density_MAE_g_cm2",
                    "error": dif.abs().mean(),
                }
            )
        for key in ["source_prevalence", "logistic", PRIMARY]:
            dif = pred.loc[ids[known], key] - (y[known] <= CUT).astype(float)
            accuracy.append(
                {
                    "scope": scope,
                    "method": key,
                    "metric": "Brier",
                    "error": (dif**2).mean(),
                }
            )
    rng = np.random.default_rng(534)
    n = len(pts)
    k = n // 4
    methods = [*BASE, "primary_mean_3000", PRIMARY]
    xx = [rankings[m].to_numpy() for m in methods]
    event = bmd.le(CUT).to_numpy(float)
    point = np.array([allocation(x, k) @ event for x in xx])
    diffs = []
    for _ in range(2000):
        counts = np.bincount(rng.integers(n, size=n), minlength=n)
        hits = np.array([allocation(x, k, counts) @ event for x in xx])
        diffs.append(hits[-1] - hits[:-1])
    ci = np.quantile(diffs, [0.025, 0.975], axis=0)
    paired = pd.DataFrame(
        {
            "comparator": methods[:-1],
            "extra_cases": point[-1] - point[:-1],
            "lo": ci[0],
            "hi": ci[1],
        }
    )
    for frame, file in [
        (pd.DataFrame(rows), "validation"),
        (pd.DataFrame(work), "cutoff_validation"),
        (pd.DataFrame(accuracy), "accuracy"),
        (paired, "paired"),
        (pd.DataFrame(choices), "allocations"),
    ]:
        save(frame, file + ".csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
