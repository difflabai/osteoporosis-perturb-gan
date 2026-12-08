"""Evaluate frozen assay priorities against measured ionized calcium and second exams."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from hospital import eicu, mimic
from inputs import FEATURES, HERE, save, source, survey

BASE = ["uniform", "total", "payne", "linear", "logistic", "real"]
PRIMARY = "primary_3000"


def captured(scores, low, k):
    boundary = np.partition(scores, len(scores) - k)[len(scores) - k]
    high = scores > boundary
    tie = scores == boundary
    return low[high].sum() + (k - high.sum()) * low[tie].mean()


def frozen(cache, label, d):
    if label == "survey":
        path = HERE / "forecasts.csv"
    else:
        path = cache / f"{label}-forecasts.csv"
        hashes = pd.read_csv(HERE / "hospital_forecast_hashes.csv").set_index("cohort")
        assert (
            hashlib.sha256(path.read_bytes()).hexdigest() == hashes.loc[label, "sha256"]
        )
    f = pd.read_csv(path).set_index("id")
    assert f.index.equals(d.index)
    return f


def assess_cohort(label, d, f, t, metrics, paired, assays):
    y = d.ion.to_numpy()
    low = y < 1.15
    k = len(y) // 4
    for col in f.filter(like="risk_"):
        name = col.removeprefix("risk_")
        risk = f[col].to_numpy()
        flag = risk >= t.loc[name, "threshold"]
        estimate = f.get("mean_" + name)
        brier = (
            np.nan
            if name in ["total", "payne", "linear"]
            else np.mean((low - risk) ** 2)
        )
        metrics.append(
            {
                "cohort": label,
                "method": name,
                "n": len(y),
                "low": low.sum(),
                "slots": k,
                "found": captured(risk, low, k),
                "found_below_112": captured(risk, y < 1.12, k),
                "low_below_112": (y < 1.12).sum(),
                "tests_at_frozen_cut": flag.sum(),
                "low_at_frozen_cut": low[flag].sum(),
                "brier": brier,
                "mae": np.mean(abs(y - estimate)) if estimate is not None else np.nan,
            }
        )
    if label in ["survey", "mimic", "eicu"]:
        rng = np.random.default_rng(20261208)
        risk = f[["risk_" + v for v in [PRIMARY, *BASE]]].to_numpy()
        results = []
        for _ in range(2000):
            sample = rng.integers(len(y), size=len(y))
            found = np.array([captured(r, low[sample], k) for r in risk[sample].T])
            results.append(found[0] - found[1:])
        lower, upper = np.quantile(results, [0.025, 0.975], axis=0)
        for i, base in enumerate(BASE):
            diff = captured(risk[:, 0], low, k) - captured(risk[:, i + 1], low, k)
            paired.append(
                {
                    "cohort": label,
                    "comparator": base,
                    "additional": diff,
                    "lower": lower[i],
                    "upper": upper[i],
                }
            )
    raw = d.total.to_numpy()
    corrected = np.round(raw + 0.02 * (40 - d.albumin.to_numpy()), 10)
    for group, keep in [
        ("all", np.ones(len(y), bool)),
        ("albumin_below_35", d.albumin.to_numpy() < 35),
    ]:
        for method, score in [("total", raw), ("payne", corrected)]:
            flag = score < 2.10
            assays.append(
                {
                    "cohort": label,
                    "subgroup": group,
                    "method": method,
                    "n": keep.sum(),
                    "low": (low & keep).sum(),
                    "flagged": (flag & keep).sum(),
                    "found": (flag & low & keep).sum(),
                    "missed": (~flag & low & keep).sum(),
                    "false_alerts": (flag & ~low & keep).sum(),
                    "raw_low_reclassified_nonlow": (
                        (raw < 2.10) & (corrected >= 2.10) & low & keep
                    ).sum(),
                }
            )


def repeats(cache, d, write):
    r = (
        pd.read_fwf(
            source(cache, "labse.dat"),
            colspecs=[(0, 5), (8, 10), (275, 279)],
            names=["id", "days", "repeat"],
            na_values={"repeat": ["8888"]},
        )
        .dropna(subset=["repeat"])
        .set_index("id", verify_integrity=True)
    )
    j = d.join(r, how="inner")
    assert j["repeat"].between(1.06, 1.62).all()
    rows = []
    for cut in [1.15, 1.12]:
        for initial, sub in j.groupby(j.ion < cut):
            rows.append(
                {
                    "cutoff": cut,
                    "initial_low": initial,
                    "n": len(sub),
                    "repeat_low": (sub["repeat"] < cut).sum(),
                    "days_median": sub.days.median(),
                    "mean_absolute_change": (sub["repeat"] - sub.ion).abs().mean(),
                }
            )
    save(pd.DataFrame(rows), "repeatability.csv", write)


def evaluate(cache, write):
    t = pd.read_csv(HERE / "thresholds.csv").set_index("method")
    metrics = []
    paired = []
    assays = []
    coverage = []
    dev = survey(cache, 1, True)
    low, high = dev[FEATURES].quantile(0.01), dev[FEATURES].quantile(0.99)
    for label, d in [
        ("survey", survey(cache, 2, True)),
        ("mimic", mimic(cache, True)),
        ("eicu", eicu(cache, True)),
    ]:
        f = frozen(cache, label, d)
        outside = ((d[FEATURES] < low) | (d[FEATURES] > high)).any(axis=1)
        coverage.append(
            {
                "cohort": label,
                "people_with_routine_panel": d.attrs["routine_panels"],
                "paired_people": len(d),
                "outside_development_1st_to_99th": outside.sum(),
                "observed_fraction_low": (d.ion < 1.15).mean(),
                "predicted_fraction_low": f.risk_primary_3000.mean(),
            }
        )
        assess_cohort(label, d, f, t, metrics, paired, assays)
        if label == "survey":
            repeats(cache, d, write)
        else:
            idx = d.gap <= 15
            assess_cohort(label + "_15min", d[idx], f[idx], t, metrics, paired, assays)
    for rows, name in [
        (metrics, "performance"),
        (paired, "paired"),
        (assays, "clinical_cutoffs"),
        (coverage, "coverage"),
    ]:
        save(pd.DataFrame(rows), name + ".csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
