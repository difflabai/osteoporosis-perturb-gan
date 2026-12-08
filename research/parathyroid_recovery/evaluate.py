"""Test held forecasts and the two published PTH thresholds against recorded cases."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import FEATURES, HERE, baseline, outcomes, source, table
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score


def allocate(score, k):
    threshold = np.partition(score, -k)[-k]
    high, tie = score > threshold, score == threshold
    return high + tie * ((k - high.sum()) / tie.sum())


def performance(group, forecasts, subset):
    y = group.hbs.to_numpy(int)
    rows = []
    for method in forecasts.columns.drop("id"):
        p = group[method].to_numpy()
        found = allocate(p, len(y) // 2) @ y
        rows.append(
            {
                "subset": subset,
                "method": method,
                "n": len(y),
                "events": y.sum(),
                "slots": len(y) // 2,
                "found": found,
                "sensitivity": found / y.sum(),
                "observed": y.mean(),
                "predicted": p.mean(),
                "brier": np.mean((p - y) ** 2),
                "auc": roc_auc_score(y, p),
            }
        )
    return rows


def scores(frame, write):
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    held = frame.loc[~frame.dev].merge(forecasts, on="id", validate="one_to_one")
    assert len(held) == len(forecasts) == 39
    rows = performance(held, forecasts, "all")
    seen = pd.MultiIndex.from_frame(frame.loc[frame.dev, FEATURES])
    duplicate = pd.MultiIndex.from_frame(held[FEATURES]).isin(seen)
    rows += performance(held.loc[~duplicate], forecasts, "exclude_shared_profiles")
    table(pd.DataFrame(rows), "scores.csv", write)
    y = held.hbs.to_numpy(int)
    model, real, pth = (
        held[col].to_numpy() for col in ["primary_3000", "logistic", "pth_only"]
    )

    def compare(i):
        k = len(i) // 2
        return [
            np.mean((model[i] - y[i]) ** 2 - (real[i] - y[i]) ** 2),
            (allocate(model[i], k) - allocate(pth[i], k)) @ y[i],
        ]

    rng = np.random.default_rng(105)
    first = compare(np.arange(len(y)))
    boot = [compare(rng.integers(len(y), size=len(y))) for _ in range(5000)]
    lo, hi = np.quantile(boot, [0.025, 0.975], axis=0)
    table(
        pd.DataFrame(
            {
                "metric": ["brier_minus_real", "cases_minus_pth"],
                "difference": first,
                "lo": lo,
                "hi": hi,
            }
        ),
        "paired.csv",
        write,
    )


def intervals(a, n):
    if n == 0:
        return (np.nan, np.nan, np.nan)
    lo, hi = binomtest(int(a), int(n)).proportion_ci(method="wilson")
    return a / n, lo, hi


def thresholds(frame, write):
    rows = []
    for missing, group in [
        ("measured_only", frame.dropna(subset=["pth"])),
        ("review_if_missing", frame),
    ]:
        unknown = group.pth.isna()
        higher = group.pth.ge(121.05)
        for name, rule in [
            ("pth_gt_45", group.pth.gt(45)),
            ("pth_ge_121.05", higher),
            ("high_pth_or_osteitis", higher | group.osteitisfibrosa.eq(1)),
        ]:
            positive = rule | unknown
            case = group.hbs.eq(1)
            tp, fp, fn, tn = [
                int(z.sum())
                for z in [
                    positive & case,
                    positive & ~case,
                    ~positive & case,
                    ~positive & ~case,
                ]
            ]
            row = {
                "scope": missing,
                "rule": name,
                "n": len(group),
                "flagged": tp + fp,
                "tp": tp,
                "fp": fp,
                "fn": fn,
                "tn": tn,
            }
            for metric, (num, den) in {
                "sensitivity": (tp, tp + fn),
                "specificity": (tn, tn + fp),
                "ppv": (tp, tp + fp),
            }.items():
                row[metric], row[metric + "_lo"], row[metric + "_hi"] = intervals(
                    num, den
                )
            rows.append(row)
    table(pd.DataFrame(rows), "thresholds.csv", write)
    subgroups = []
    for col in ["osteoporosis", "fractures", "osteitisfibrosa"]:
        for level, part in frame.groupby(col):
            rate, lo, hi = intervals(part.hbs.sum(), len(part))
            subgroups.append(
                {
                    "feature": col,
                    "present": level,
                    "n": len(part),
                    "cases": part.hbs.sum(),
                    "rate": rate,
                    "lo": lo,
                    "hi": hi,
                }
            )
    table(pd.DataFrame(subgroups), "skeletal_history.csv", write)
    # Preserve subgroup overlap when testing how much the alternative rule adds.
    both = frame.dropna(subset=["pth"]).copy()
    both["pth_band"] = np.select(
        [both.pth.gt(45) & both.pth.lt(121.05), both.pth.ge(121.05)],
        ["middle", "high"],
        default="low",
    )
    table(
        both.groupby(["pth_band", "osteitisfibrosa"])
        .hbs.agg(n="size", cases="sum")
        .reset_index(),
        "pth_and_osteitis.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = source(args.cache)
    frame = outcomes(path, baseline(path))
    scores(frame, args.write)
    thresholds(frame, args.write)
