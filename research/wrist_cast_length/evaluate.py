"""Open Brazilian follow-up after freezing the Finnish prediction rule."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr, t
from sklearn.metrics import roc_auc_score
from source import FEATURES, HERE, baseline, table, workbook

BINARY = ["tilt_over10", "loss", "complication", "shoulder", "malunion"]
CONTINUOUS = ["dash2", "dash24", "prwe12", "dorsal12"]


def records(cache):
    names = {
        "ID": "id",
        "PT 12W": "palmar12",
        "DASH 2W": "dash2",
        "DASH24W": "dash24",
        "PRWE12W": "prwe12",
        "reduction loss (y=1, n=0)": "loss",
        "malunion(1=yes/0=no)": "malunion",
        "COMPLICATION": "code",
    }
    d = pd.read_excel(workbook(cache, "brazil"), usecols=lambda x: x.strip() in names)
    d.columns = [names[x.strip()] for x in d.columns]
    d = d.dropna(subset=["id"])
    # The deposit distinguishes several kinds of unavailable visits with text.
    for column in ("palmar12", "dash2", "dash24", "prwe12"):
        d[column] = pd.to_numeric(
            d[column].replace(["N", "XXXX", "XXXXX"], np.nan), errors="raise"
        )
    d["dash2_as_recorded"] = d.dash2
    # Five numbers exceed the validated 0–100 scale. Carry originals into the audit.
    d["dash2"] = d.dash2.where(d.dash2.between(0, 100))
    d["dorsal12"] = -d.palmar12
    d["tilt_over10"] = d.dorsal12.gt(10).where(d.dorsal12.notna()).astype(float)
    d["complication"] = d.code.ne(0).where(d.code.notna()).astype(float)
    d["shoulder"] = d.code.eq(1).where(d.code.notna()).astype(float)
    assert set(d.code.dropna()).issubset({0, 1, 1.2, 2, 3})
    for col in ["loss", "malunion"]:
        assert set(d[col].dropna()).issubset({0, 1})
    for col in ["dash2", "dash24", "prwe12"]:
        assert d[col].dropna().between(0, 100).all()
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    result = forecasts.merge(
        baseline(cache), on=["id", *FEATURES], validate="one_to_one"
    ).merge(d, on="id", validate="one_to_one")
    assert len(result) == 128
    return result


def wilson(p, n):
    z = norm.ppf(0.975)
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return mid - half, mid + half


def difference(a, b, binary):
    av, bv = a.mean(), b.mean()
    delta = av - bv
    if binary:
        al, ah = wilson(av, len(a))
        bl, bh = wilson(bv, len(b))
        return (
            delta,
            delta - np.hypot(av - al, bh - bv),
            delta + np.hypot(ah - av, bv - bl),
        )
    va, vb = a.var() / len(a), b.var() / len(b)
    df = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
    half = t.ppf(0.975, df) * np.sqrt(va + vb)
    return delta, delta - half, delta + half


def treatment_results(groups):
    effects = []
    extremes = []
    for group, g in groups.items():
        long, short = (g.loc[g.group.eq(i)] for i in (1, 2))
        for metric in [*BINARY, *CONTINUOUS]:
            a, b = long[metric].dropna(), short[metric].dropna()
            binary = metric in BINARY
            delta, lo, hi = difference(a, b, binary)
            effects.append(
                [
                    group,
                    metric,
                    len(long),
                    len(a),
                    a.sum() if binary else a.mean(),
                    len(short),
                    len(b),
                    b.sum() if binary else b.mean(),
                    delta,
                    lo,
                    hi,
                ]
            )
            if group == "higher" and metric in ["tilt_over10", "loss", "dash2"]:
                limit = 100 if metric == "dash2" else 1
                a_lo, a_hi = (
                    a.sum() / len(long),
                    (a.sum() + (len(long) - len(a)) * limit) / len(long),
                )
                b_lo, b_hi = (
                    b.sum() / len(short),
                    (b.sum() + (len(short) - len(b)) * limit) / len(short),
                )
                extremes.append(
                    [
                        metric,
                        len(long) - len(a),
                        len(short) - len(b),
                        a_lo - b_hi,
                        a_hi - b_lo,
                    ]
                )
    cols = [
        "cohort",
        "metric",
        "above_total",
        "above_measured",
        "above_events_or_mean",
        "below_total",
        "below_measured",
        "below_events_or_mean",
        "difference",
        "low95",
        "high95",
    ]
    return pd.DataFrame(effects, columns=cols), pd.DataFrame(
        extremes,
        columns=[
            "metric",
            "above_missing",
            "below_missing",
            "best_long_difference",
            "worst_long_difference",
        ],
    )


def prognosis(groups):
    methods = [
        "incidence",
        "tilt_only",
        "logistic",
        *[
            f"{v}_{s}"
            for v in ("primary", "challenger")
            for s in (750, 1500, 3000, "fresh", "generated")
        ],
    ]
    rows = []
    for group, g in groups.items():
        if group in ["higher", "lower"]:
            continue
        m = g.dropna(subset=["tilt_over10"])
        y = m.tilt_over10.to_numpy()
        rng = np.random.default_rng(217)
        idx = rng.integers(len(y), size=(5000, len(y)))
        for method in methods:
            p = m[method].to_numpy()
            losses = (p - y) ** 2
            delta = losses - (m.logistic.to_numpy() - y) ** 2
            lo, hi = np.percentile(delta[idx].mean(axis=1), [2.5, 97.5])
            # Hold half the whole stratum for review, including people with absent readings.
            top = g.sort_values([method, "id"], ascending=[False, True]).head(
                len(g) // 2
            )
            if g[method].nunique() == 1:
                found = y.sum() * len(top) / len(g)
                tested = len(m) * len(top) / len(g)
            else:
                found = top.tilt_over10.sum()
                tested = top.tilt_over10.count()
            rows.append(
                [
                    group,
                    method,
                    len(g),
                    len(y),
                    int(y.sum()),
                    p.mean(),
                    losses.mean(),
                    roc_auc_score(y, p),
                    delta.mean(),
                    lo,
                    hi,
                    len(top),
                    tested,
                    found,
                ]
            )
    return pd.DataFrame(
        rows,
        columns=[
            "cohort",
            "method",
            "n",
            "measured",
            "events",
            "mean_risk",
            "brier",
            "auc",
            "brier_minus_logistic",
            "diff_low95",
            "diff_high95",
            "review_places",
            "review_measured",
            "review_events",
        ],
    )


def evaluate(cache, write):
    d = records(cache)
    older = d.loc[d.age.ge(65)]
    groups = {
        "older": older,
        "higher": older.loc[older.primary_half.eq("higher")],
        "lower": older.loc[older.primary_half.eq("lower")],
        "older_low_trauma": older.loc[older.mechanism.eq(1)],
        "all": d,
    }
    table(
        d[["id", "age", "mechanism", "group", "primary_half", *BINARY, *CONTINUOUS]],
        "observations.csv",
        write,
    )
    variants = []
    for label, func in [
        ("available_in_scale", lambda x: x.where(x.between(0, 100))),
        ("cap_at_100", lambda x: x.clip(upper=100)),
        (
            "raw_30_item_total_if_above_100",
            lambda x: x.where(x.le(100), (x / 30 - 1) * 25),
        ),
    ]:
        for cohort, g in groups.items():
            a, b = (
                func(g.loc[g.group.eq(i), "dash2_as_recorded"]).dropna() for i in (1, 2)
            )
            variants.append(
                [
                    label,
                    cohort,
                    len(a),
                    len(b),
                    a.mean(),
                    b.mean(),
                    *difference(a, b, False),
                ]
            )
    table(
        pd.DataFrame(
            variants,
            columns=[
                "handling",
                "cohort",
                "above_n",
                "below_n",
                "above_mean",
                "below_mean",
                "difference",
                "low95",
                "high95",
            ],
        ),
        "dash_sensitivity.csv",
        write,
    )
    table(
        d.loc[
            d.dash2_as_recorded.gt(100),
            ["id", "age", "group", "primary_half", "dash2_as_recorded"],
        ],
        "invalid_dash.csv",
        write,
    )
    treatment, bounds = treatment_results(groups)
    table(treatment, "cast_effects.csv", write)
    table(bounds, "missing_bounds.csv", write)
    table(prognosis(groups), "held_scores.csv", write)
    policy = treatment.loc[
        treatment.cohort.eq("higher"), ["metric", "difference", "low95", "high95"]
    ].copy()
    policy.iloc[:, 1:] *= len(groups["higher"]) / len(older)
    table(policy, "selective_long_vs_short.csv", write)
    pairs = older[["dorsal12", "prwe12"]].dropna()
    rho, p = spearmanr(pairs.dorsal12, pairs.prwe12)
    table(
        pd.DataFrame([{"paired": len(pairs), "spearman": rho, "p": p}]),
        "alignment_and_function.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
