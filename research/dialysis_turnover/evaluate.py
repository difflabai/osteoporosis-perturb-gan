"""Compare held predictions with the authors' turnover classification on biopsy."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, baseline, outcomes, source, table
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score

PRIMARY = "primary_3000"
COMPARATORS = ["lowest_pth", "lowest_ap", "logistic", "stratum", "incidence"]


def count_interval(events, n):
    if not n:
        return np.nan, np.nan
    ci = binomtest(int(events), int(n)).proportion_ci()
    return ci.low, ci.high


def sample_by_stratum(d):
    rng = np.random.default_rng(79133)
    samples = []
    for level in sorted(d.stratum.unique()):
        ids = np.flatnonzero(d.stratum == level)
        samples.append(rng.choice(ids, size=(4000, len(ids)), replace=True))
    return np.concatenate(samples, axis=1)


def top(scores, k):
    scores = np.round(scores, 12)
    edge = np.partition(scores, -k, axis=-1)[..., -k, None]
    fixed, ties = scores > edge, scores == edge
    return fixed + ties * (
        (k - fixed.sum(axis=-1, keepdims=True)) / ties.sum(axis=-1, keepdims=True)
    )


def evaluate(d, write):
    held = d.loc[~d.dev].set_index("id").sort_index()
    risks = pd.read_csv(HERE / "forecasts.csv").set_index("id").sort_index()
    pd.testing.assert_index_equal(held.index, risks.index)
    reviews = pd.read_csv(HERE / "reviews.csv")
    accuracy, comparison, calibration = [], [], []
    for group, g in reviews.groupby("group"):
        scores = g.pivot(index="id", columns="method", values="score")
        weights = g.pivot(index="id", columns="method", values="review")
        people = held.loc[scores.index]
        y = people.low_turnover.to_numpy()
        k = 12 if group == "all" else 6
        assert len(y) == (38 if group == "all" else 24)
        b = sample_by_stratum(people)
        bootstrap, counts = {}, {}
        for method in scores:
            w = weights[method].to_numpy()
            s = scores[method].to_numpy()
            np.testing.assert_allclose(top(s, k), w)
            counts[method] = w @ y
            bootstrap[method] = (top(s[b], k) * y[b]).sum(1)
            accuracy.append(
                [
                    group,
                    method,
                    len(y),
                    k,
                    y.sum(),
                    w @ y,
                    *np.quantile(bootstrap[method], [0.025, 0.975]),
                ]
            )
            if method in risks:
                p = risks.loc[people.index, method].to_numpy()
                err = (p - y) ** 2
                calibration.append(
                    [
                        group,
                        method,
                        len(y),
                        y.sum(),
                        p.mean(),
                        err.mean(),
                        roc_auc_score(y, p),
                        *np.quantile(err[b].mean(1), [0.025, 0.975]),
                    ]
                )
        for method in COMPARATORS:
            diff = bootstrap[PRIMARY] - bootstrap[method]
            exchange = abs(weights[PRIMARY] - weights[method]).sum() / 2
            comparison.append(
                [
                    group,
                    method,
                    counts[PRIMARY] - counts[method],
                    *np.quantile(diff, [0.025, 0.975]),
                    exchange,
                ]
            )
    table(
        pd.DataFrame(
            accuracy,
            columns=[
                "group",
                "method",
                "patients",
                "places",
                "low_turnover",
                "found",
                "lower",
                "upper",
            ],
        ),
        "selection.csv",
        write,
    )
    table(
        pd.DataFrame(
            comparison,
            columns=[
                "group",
                "comparator",
                "extra_found",
                "lower",
                "upper",
                "places_exchanged",
            ],
        ),
        "paired.csv",
        write,
    )
    table(
        pd.DataFrame(
            calibration,
            columns=[
                "group",
                "method",
                "patients",
                "low_turnover",
                "mean_predicted",
                "brier",
                "auc",
                "brier_low",
                "brier_high",
            ],
        ),
        "performance.csv",
        write,
    )


def pathology(d, write):
    summaries, thresholds, tissue = [], [], []
    for scope, people in [("all", d), ("held", d.loc[~d.dev])]:
        labels = {
            "all": np.ones(len(people), bool),
            "pth_low": people.stratum.eq("low"),
            "pth_middle": people.stratum.eq("middle"),
            "pth_high": people.stratum.eq("high"),
            "previous_surgery": people.surgery.eq(1),
            "no_surgery": people.surgery.eq(0),
            "age_65_plus": people.age.ge(65),
            "younger": people.age.lt(65),
            "low_volume": people.volume.eq(0),
            "normal_volume": people.volume.eq(1),
            "high_volume": people.volume.eq(2),
            "mineralization_0": people.mineralization.eq(0),
            "mineralization_1": people.mineralization.eq(1),
        }
        for label, mask in labels.items():
            g = people.loc[mask]
            cases = g.low_turnover.sum()
            summaries.append(
                [
                    scope,
                    label,
                    len(g),
                    cases,
                    g.turnover.eq(1).sum(),
                    g.turnover.eq(2).sum(),
                    *count_interval(cases, len(g)),
                    g.volume.eq(0).sum(),
                    g.mineralization.eq(1).sum(),
                    g.pth.median(),
                    g.ap.median(),
                    g.formation.median(),
                ]
            )
        for cutoff in [103.8, 130]:
            test, y = people.pth.lt(cutoff), people.low_turnover.eq(1)
            tp, fp, fn, tn = [
                (x & z).sum()
                for x, z in [(test, y), (test, ~y), (~test, y), (~test, ~y)]
            ]
            thresholds.append(
                [
                    scope,
                    cutoff,
                    tp,
                    fp,
                    fn,
                    tn,
                    tp / (tp + fn),
                    tn / (tn + fp),
                    tp / (tp + fp),
                    tn / (tn + fn),
                ]
            )
    for (t, m, v), g in d.groupby(["turnover", "mineralization", "volume"]):
        tissue.append(
            [
                t,
                m,
                v,
                len(g),
                g.formation.min(),
                g.formation.median(),
                g.formation.max(),
                g.mineral_lag.median(),
                g.bone_volume.median(),
            ]
        )
    table(
        pd.DataFrame(
            summaries,
            columns=[
                "scope",
                "stratum",
                "n",
                "low",
                "normal",
                "high",
                "low_ci_lower",
                "low_ci_upper",
                "low_volume",
                "mineralization_1",
                "median_pth",
                "median_ap",
                "median_formation",
            ],
        ),
        "strata.csv",
        write,
    )
    table(
        pd.DataFrame(
            thresholds,
            columns=[
                "scope",
                "pth_cutoff",
                "TP",
                "FP",
                "FN",
                "TN",
                "sensitivity",
                "specificity",
                "PPV",
                "NPV",
            ],
        ),
        "thresholds.csv",
        write,
    )
    table(
        pd.DataFrame(
            tissue,
            columns=[
                "T",
                "M",
                "V",
                "n",
                "formation_min",
                "formation_median",
                "formation_max",
                "median_mineral_lag",
                "median_volume",
            ],
        ),
        "biopsies.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = source(args.cache)
    data = outcomes(path, baseline(path))
    evaluate(data, args.write)
    pathology(data, args.write)
