"""Evaluate frozen block offers using the actual randomized treatment and pain grade."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, baseline, outcomes, table
from scipy.stats import norm

PRIMARY = "primary_3000"
ENDPOINTS = [
    "PainPosit",
    "Bestangle",
    "Nooftrials",
    "T2Spinal",
    "ansthSatsf",
    "SatsfY_N",
    "Pain30min",
]


def bootstrap(arm):
    rng = np.random.default_rng(9277)
    groups = [np.flatnonzero(arm == a) for a in [1, 2]]
    return np.column_stack([rng.choice(ids, size=(20000, len(ids))) for ids in groups])


def wilson(k, n):
    p = k / n
    z = norm.ppf(0.975)
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    spread = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return mid - spread, mid + spread


def difference(k1, n1, k0, n0):
    p1, p0 = k1 / n1, k0 / n0
    lo1, hi1 = wilson(k1, n1)
    lo0, hi0 = wilson(k0, n0)
    return (
        p1 - p0,
        p1 - p0 - np.hypot(p1 - lo1, hi0 - p0),
        p1 - p0 + np.hypot(hi1 - p1, p0 - lo0),
    )


def evaluate(h, f, o, write):
    arm = h.Group.to_numpy(int)
    grades = h.PainPosit.to_numpy()
    assert np.isin(grades, [1, 2, 3, 4]).all()
    y = (grades <= 2).astype(float)
    k = arm - 1
    ix = np.arange(len(h))
    predictors = {
        m: v.set_index("person").loc[h.index, ["p_control", "p_peng"]].to_numpy()
        for m, v in f.groupby("method")
    }
    m = predictors["logistic"]
    sample = bootstrap(arm)
    brier = []
    for name, probs in predictors.items():
        err = (probs[ix, k] - y) ** 2
        brier.append((name, err.mean(), err[arm == 1].mean(), err[arm == 2].mean()))
    table(
        "errors.csv",
        pd.DataFrame(brier, columns=["method", "brier", "control_brier", "peng_brier"]),
        write,
    )
    policies = {}
    for rule, frame in o.groupby("rule"):
        v = frame.set_index("person").loc[h.index]
        policies[rule + "_half"] = v.half.to_numpy()
        if v.unlimited.notna().all():
            policies[rule + "_unlimited"] = v.unlimited.to_numpy()
    policies.update(all_peng=np.ones(len(h)), all_control=np.zeros(len(h)))
    all_values = {}
    all_raw = {}
    rows = []
    for name, q in policies.items():
        pr = np.column_stack([1 - q, q])
        match = pr[ix, k]
        raw = 2 * match * y
        adjust = (pr * m).sum(axis=1) + 2 * match * (y - m[ix, k])
        all_values[name] = adjust
        all_raw[name] = raw
        rows.append(
            (
                name,
                q.sum(),
                match.sum(),
                np.minimum(policies[PRIMARY + "_half"], q).sum(),
                adjust.mean(),
                raw.mean(),
            )
        )
    table(
        "policy_values.csv",
        pd.DataFrame(
            rows,
            columns=[
                "policy",
                "blocks_offered",
                "matched_assignments",
                "overlap_with_primary_half",
                "adjusted_success",
                "ipw_success",
            ],
        ),
        write,
    )
    comparisons = []
    for candidate, reference, corrected in [
        (PRIMARY + "_half", x + "_half", True)
        for x in ["random", "baseline_pain", "logistic"]
    ] + [(PRIMARY + "_unlimited", x, False) for x in ["all_peng", "all_control"]]:
        delta = all_values[candidate] - all_values[reference]
        alpha = 0.025 / 3 if corrected else 0.025
        lo, hi = np.quantile(delta[sample].mean(axis=1), [alpha, 1 - alpha])
        comparisons.append(
            (
                candidate,
                reference,
                delta.mean(),
                lo,
                hi,
                (all_raw[candidate] - all_raw[reference]).mean(),
            )
        )
    table(
        "comparisons.csv",
        pd.DataFrame(
            comparisons,
            columns=[
                "policy",
                "comparator",
                "difference",
                "low",
                "high",
                "ipw_difference",
            ],
        ),
        write,
    )


def observed(d, write):
    counts = []
    contrasts = []
    desc = []
    for part, frame in [("development", d[~d.held]), ("held", d[d.held]), ("all", d)]:
        for arm, g in frame.groupby("Group"):
            valid = g.PainPosit.dropna()
            assert np.isin(valid, [1, 2, 3, 4]).all()
            grades = [(valid == i).sum() for i in range(1, 5)]
            counts.append(
                (part, int(arm), len(g), len(valid), *grades, (valid <= 2).sum())
            )
            for field in ["Age", "VASBasal", *ENDPOINTS]:
                s = g[field].dropna()
                desc.append(
                    (
                        part,
                        int(arm),
                        field,
                        len(s),
                        s.mean(),
                        s.std(),
                        s.median(),
                        s.min(),
                        s.max(),
                    )
                )
        a = frame.loc[frame.Group == 2, "PainPosit"].dropna()
        b = frame.loc[frame.Group == 1, "PainPosit"].dropna()
        for tag, cut in [
            ("painless", 1),
            ("no_severe_pain", 2),
            ("no_rescue_grade", 3),
        ]:
            contrasts.append(
                (
                    part,
                    tag,
                    *difference((a <= cut).sum(), len(a), (b <= cut).sum(), len(b)),
                )
            )
    table(
        "grade_counts.csv",
        pd.DataFrame(
            counts,
            columns=[
                "split",
                "arm",
                "people",
                "graded",
                "grade1",
                "grade2",
                "grade3",
                "grade4",
                "no_severe_pain",
            ],
        ),
        write,
    )
    table(
        "pain_contrasts.csv",
        pd.DataFrame(
            contrasts,
            columns=["split", "endpoint", "peng_minus_control", "low", "high"],
        ),
        write,
    )
    table(
        "measurements.csv",
        pd.DataFrame(
            desc,
            columns=[
                "split",
                "arm",
                "field",
                "n",
                "mean",
                "sd",
                "median",
                "min",
                "max",
            ],
        ),
        write,
    )
    cross = []
    for arm, g in d.groupby("Group"):
        for cols in [["PainPosit", "Bestangle"], ["ansthSatsf", "SatsfY_N"]]:
            for (a, b), v in g.groupby(cols, dropna=False).size().items():
                cross.append((arm, cols[0], a, cols[1], b, v))
    table(
        "overlap.csv",
        pd.DataFrame(
            cross,
            columns=["arm", "first", "first_value", "second", "second_value", "people"],
        ),
        write,
    )
    out = []
    for arm in [1, 2]:
        dev = d[(d.Group == arm) & ~d.held]
        for feature in ["Age", "VASBasal"]:
            for label, group in [("development", dev), ("all_held", d[d.held])]:
                v = group[feature]
                out.append(
                    (
                        arm,
                        feature,
                        label,
                        len(v),
                        v.isna().sum(),
                        v.min(),
                        v.max(),
                        ((v < dev[feature].min()) | (v > dev[feature].max())).sum(),
                    )
                )
    table(
        "support.csv",
        pd.DataFrame(
            out,
            columns=[
                "training_arm",
                "feature",
                "sample",
                "rows",
                "missing",
                "min",
                "max",
                "outside_training_range",
            ],
        ),
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    d = outcomes(a.cache, baseline(a.cache), ENDPOINTS)
    evaluate(
        d[d.held],
        pd.read_csv(HERE / "forecasts.csv"),
        pd.read_csv(HERE / "offers.csv"),
        a.write,
    )
    observed(d, a.write)
