"""Score the frozen appointments against scan results and recorded hip fractures."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort_data import CUT, FEATURES, HERE, french, store, us
from infer import allocate, profile

BASE = [
    "uniform",
    "age",
    "lean",
    "slow",
    "points",
    "density_cell",
    "density_logistic",
    "density_no_gait",
    "density_ridge_mean",
    "hip_logistic",
    "hip_no_gait",
    "hip_cell",
]
DENSITY = "density_primary_3000"
HIP = "hip_primary_3000"


def expected(score, members, events, k):
    # Rows are bootstrap cohorts. Merge equally ranked profiles before filling slots.
    _, group = np.unique(-np.round(score, 11), return_inverse=True)
    matrix = np.eye(group.max() + 1)[group]
    sizes = members @ matrix
    positives = events @ matrix
    before = sizes.cumsum(axis=1) - sizes
    count = np.clip(k - before, 0, sizes)
    share = np.divide(
        count, sizes, out=np.zeros_like(count, dtype=float), where=sizes > 0
    )
    return (share * positives).sum(axis=1)


def evaluate(cache, write):
    archive = pd.read_csv(HERE / "individual_forecasts.csv")
    scores = pd.read_csv(HERE / "profile_forecasts.csv").set_index("profile")
    fresh = pd.read_csv(HERE / "fresh_forecasts.csv").set_index("profile")
    for m in (DENSITY, HIP):
        scores[m + "_fresh"] = fresh[m]
    methods = [
        m
        for m in scores
        if m not in FEATURES and (not m.endswith("_mean") or m == "density_ridge_mean")
    ]
    rank = scores[methods].copy()
    rank["density_ridge_mean"] *= -1
    rows = []
    stats = []
    calibration = []
    checks = []
    cohorts = {}
    us_eval = us(cache, 2, True)
    for phase, d in [(1, us(cache, 1, True)), (2, us_eval)]:
        for key, mask in {
            "all": np.ones(len(d), bool),
            "all_predictors": d.available,
            "missing_gait": ~d.gait_measured,
            "missing_bmi": ~d.bmi_measured,
            "missing_any_predictor": ~d.available,
        }.items():
            g = d[mask]
            checks.append(
                {
                    "phase": phase,
                    "subset": key,
                    "women": len(g),
                    "valid_scans": g.density.notna().sum(),
                    "known_low": (g.density <= CUT).sum(),
                }
            )
    cohorts["US_phase2"] = us_eval[us_eval.available]
    cohorts["French_evaluation"] = french(cache, "evaluation", True)
    cohorts["French_all"] = french(cache, "all", True)
    for name, d in cohorts.items():
        is_us = name == "US_phase2"
        arc = archive[archive.cohort == ("us_phase2" if is_us else "france")].set_index(
            "id"
        )
        if name == "French_evaluation":
            arc = arc[arc.evaluation]
        np.testing.assert_array_equal(arc.index, d.index)
        ids = profile(d[FEATURES])
        np.testing.assert_array_equal(arc.profile, ids)
        k = len(d) // 4
        measured = d.density.notna().to_numpy() if is_us else np.ones(len(d), bool)
        low = (
            (d.density <= CUT).to_numpy()
            if is_us
            else (d.density_category == 2).to_numpy()
        )
        events = {"low": low}
        if is_us:
            events["low_0558"] = (d.density <= 0.558).to_numpy()
        else:
            hip = d.fracture.astype(bool).to_numpy()
            events.update(hip=hip, hip_low=hip & low, hip_higher=hip & ~low)
        allowed = [
            m for m in methods if name != "French_all" or not m.startswith("hip_")
        ]
        for m in allowed:
            s = rank[m].to_numpy()[ids]
            for slots in [len(d) // 8, k, len(d) // 2]:
                w = allocate(s, slots)
                out = {
                    "cohort": name,
                    "method": m,
                    "slots": slots,
                    "people": len(d),
                    "valid_scans_selected": w @ measured,
                    "missing_scans_selected": w @ ~measured,
                }
                for label, y in events.items():
                    out[label + "_total"] = y.sum()
                    out[label + "_found"] = w @ y
                rows.append(out)
            if m.startswith("density_") and not m.endswith("_mean"):
                target = low
                valid = measured
            elif m.startswith("hip_") and not is_us:
                target = events["hip"]
                valid = measured
            else:
                continue
            probability = scores[m].to_numpy()[ids][valid]
            calibration.append(
                {
                    "cohort": name,
                    "method": m,
                    "n": valid.sum(),
                    "predicted": probability.mean(),
                    "observed": target[valid].mean(),
                    "brier": np.mean((probability - target[valid]) ** 2),
                }
            )
        if name == "French_all":
            continue
        for label in ["low"] if is_us else ["hip", "hip_low"]:
            y = events[label]
            cells = np.bincount(ids + 48 * y.astype(int), minlength=96)
            samples = np.random.default_rng(9125).multinomial(
                len(d), cells / len(d), size=3000
            )
            members = samples[:, :48] + samples[:, 48:]
            boot = {
                m: expected(rank[m].to_numpy(), members, samples[:, 48:], k)
                for m in [*BASE, DENSITY, HIP]
            }
            for m, comps in [
                (DENSITY, BASE + [HIP]),
                (HIP, BASE + [DENSITY]),
                ("density_logistic", ["density_no_gait"]),
                ("hip_logistic", ["hip_no_gait"]),
            ]:
                for comp in comps:
                    diff = boot[m] - boot[comp]
                    value = (
                        allocate(rank[m].to_numpy()[ids], k)
                        - allocate(rank[comp].to_numpy()[ids], k)
                    ) @ y
                    lo, hi = np.quantile(diff, [0.025, 0.975])
                    stats.append(
                        {
                            "cohort": name,
                            "endpoint": label,
                            "method": m,
                            "comparator": comp,
                            "additional_found": value,
                            "lower": lo,
                            "upper": hi,
                        }
                    )
    for data, file in [
        (rows, "review_yields"),
        (stats, "paired_differences"),
        (calibration, "calibration"),
        (checks, "access"),
    ]:
        store(pd.DataFrame(data), file + ".csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    evaluate(args.cache, args.write)
