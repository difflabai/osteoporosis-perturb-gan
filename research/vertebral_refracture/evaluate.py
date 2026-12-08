"""Compare frozen rankings at the same number of early review appointments."""

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, cohort, table
from forecast import PRIMARY, RANK_ONLY
from sklearn.metrics import roc_auc_score


def allocation(scores, k):
    """Allow one row of people, or multiple participant bootstrap samples."""
    scores = np.asarray(scores)
    if k == 0:
        return np.zeros_like(scores, dtype=float)
    cut = np.partition(scores, -k, axis=-1)[..., -k, None]
    inside, ties = scores > cut, scores == cut
    return inside + ties * (
        (k - inside.sum(axis=-1, keepdims=True)) / ties.sum(axis=-1, keepdims=True)
    )


def inputs(cache):
    all_forecasts = pd.read_csv(HERE / "forecasts.csv").set_index("record")
    held = cohort(cache, "reserved", True)
    assert set(held.index) == set(all_forecasts.index) and held.index.is_unique
    valid = held.dropna(subset=["event"])
    return valid, all_forecasts.loc[valid.index]


def compare(cache, write):
    data, forecasts = inputs(cache)
    obs = data.event.to_numpy()
    k = math.ceil(len(obs) / 4)
    results = []
    for name, col in forecasts.items():
        s = col.to_numpy()
        yields = np.array([allocation(s, i) @ obs for i in range(1, len(s) + 1)])
        assert np.all(np.diff(yields) >= -1e-9)
        valid_prob = name not in RANK_ONLY
        results.append(
            [
                name,
                len(s),
                obs.sum(),
                k,
                yields[k - 1],
                yields[math.ceil(len(obs) / 2) - 1],
                np.flatnonzero(yields >= 0.8 * obs.sum() - 1e-10)[0] + 1,
                np.square(s - obs).mean() if valid_prob else np.nan,
                roc_auc_score(obs, s) if valid_prob else np.nan,
                s.mean() if valid_prob else np.nan,
            ]
        )
    table(
        pd.DataFrame(
            results,
            columns=[
                "method",
                "records",
                "events",
                "early_slots",
                "quarter_yield",
                "half_yield",
                "slots_for_80pct",
                "brier",
                "auc",
                "mean_probability",
            ],
        ),
        "scores.csv",
        write,
    )
    boot = np.random.default_rng(2207).integers(len(obs), size=(4000, len(obs)))
    pairs = [
        (PRIMARY, name)
        for name in [
            "bmd_primary_3000",
            "bmd_logistic",
            "strain_logistic",
            "age",
            "low_hip_bmd",
            "training_rate",
        ]
    ]
    pairs.append(("strain_logistic", "bmd_logistic"))
    diffs = []
    for a, b in pairs:
        s, t = forecasts[a].to_numpy(), forecasts[b].to_numpy()
        y = obs[boot]
        yr = ((allocation(s[boot], k) - allocation(t[boot], k)) * y).sum(axis=1)
        observed = (allocation(s, k) - allocation(t, k)) @ obs
        diffs.append(
            [a, b, "additional_events", observed, *np.quantile(yr, [0.025, 0.975])]
        )
        if b not in RANK_ONLY:
            gain = np.square(obs - t) - np.square(obs - s)
            diffs.append(
                [
                    a,
                    b,
                    "brier_improvement",
                    gain.mean(),
                    *np.quantile(gain[boot].mean(axis=1), [0.025, 0.975]),
                ]
            )
    table(
        pd.DataFrame(
            diffs,
            columns=[
                "method",
                "comparator",
                "measure",
                "difference",
                "low95",
                "high95",
            ],
        ),
        "paired_comparisons.csv",
        write,
    )
    threshold_rows = []
    for group, rows in [("all", data), ("age_64_77", data[data.Age.between(64, 77)])]:
        raw = rows.event.to_numpy()
        for name, cut in [("Ftot_BSI", 1.60), ("Neck_BSI", 1.90), ("LBSI", 2.21)]:
            selected = rows[name].ge(cut).to_numpy()
            hits = int(raw[selected].sum())
            no_event = raw == 0
            threshold_rows.append(
                [
                    group,
                    name,
                    cut,
                    len(raw),
                    raw.sum(),
                    selected.sum(),
                    hits,
                    raw.sum() - hits,
                    hits / raw.sum(),
                    (~selected & no_event).sum() / no_event.sum(),
                    allocation(
                        forecasts.loc[rows.index, "bmd_logistic"], int(selected.sum())
                    )
                    @ raw,
                ]
            )
    table(
        pd.DataFrame(
            threshold_rows,
            columns=[
                "population",
                "site",
                "cutoff",
                "records",
                "events",
                "reviews",
                "events_above",
                "events_below",
                "sensitivity",
                "specificity",
                "bmd_logistic_same_capacity",
            ],
        ),
        "belgian_cutoffs.csv",
        write,
    )
    counts = []
    for subset in ["development", "reserved"]:
        part = cohort(cache, subset, True)
        counts.append(
            [
                subset,
                len(part),
                int(part.event.sum()),
                part.event.eq(0).sum(),
                part.event.isna().sum(),
            ]
        )
    table(
        pd.DataFrame(
            counts, columns=["subset", "records", "positive", "negative", "invalid"]
        ),
        "workbook_counts.csv",
        write,
    )
    table(
        data[["new_fracture_yes", "new_fracture_no"]].reset_index(),
        "held_flags.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    compare(a.cache, a.write)
