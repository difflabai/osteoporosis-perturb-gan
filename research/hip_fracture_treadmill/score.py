"""Evaluate frozen treatment offers and randomized mobility and fall outcomes."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import t
from sources import ARMS, HERE, table
from statsmodels.stats.proportion import confint_proportions_2indep


def mean_interval(values, groups):
    val = np.asarray(values, dtype=float)
    mean = val.mean()
    sums = pd.Series(val - mean).groupby(np.asarray(groups)).sum()
    g = len(sums)
    margin = t.ppf(0.975, g - 1) * np.sqrt(g / (g - 1) * np.sum(sums**2)) / len(val)
    return mean, mean - margin, mean + margin


def difference(a, na, b, nb):
    lo, hi = confint_proportions_2indep(a, na, b, nb, method="newcomb", compare="diff")
    return a / na - b / nb, lo, hi


def direct(d, write):
    rows = []
    for arm, g in d.groupby("arm"):
        for visit in (1, 2, 3):
            walking = g[f"fac{visit}"]
            poma = g[f"poma{visit}"]
            adl = g.get(f"neadl{visit}", pd.Series(dtype=float))
            rows.append(
                (
                    arm,
                    visit,
                    len(g),
                    walking.notna().sum(),
                    (walking >= 4).sum(),
                    poma.count(),
                    poma.mean(),
                    poma.std(),
                    (poma - g.poma0).mean(),
                    adl.count(),
                    adl.mean(),
                )
            )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "arm",
                "visit",
                "randomized",
                "fac_measured",
                "independent",
                "poma_measured",
                "poma_mean",
                "poma_sd",
                "mean_paired_poma_change",
                "neadl_measured",
                "neadl_mean",
            ],
        ),
        "arm_outcomes.csv",
        write,
    )
    contrasts = []
    for subgroup, mask in [
        ("all", d.person.notna()),
        ("baseline_fac_below4", d.fac0 < 4),
        ("short_walk", d.long_walk == 0),
        ("long_walk", d.long_walk == 1),
        ("tmt_incomplete", d.tmt_complete == 0),
        ("tmt_complete", d.tmt_complete == 1),
    ]:
        for comparator in ["conventional", "usual"]:
            a = d[mask & (d.arm == "adaptability")]
            b = d[mask & (d.arm == comparator)]
            yes1, yes0 = a.documented.sum(), b.documented.sum()
            n1, n0 = len(a), len(b)
            m1, m0 = a.fac2.notna().sum(), b.fac2.notna().sum()
            cc, cc_lo, cc_hi = difference(yes1, m1, yes0, m0)
            rd, lo, hi = difference(yes1, n1, yes0, n0)
            contrasts.append(
                (
                    subgroup,
                    comparator,
                    yes1,
                    m1,
                    n1,
                    yes0,
                    m0,
                    n0,
                    rd,
                    lo,
                    hi,
                    cc,
                    cc_lo,
                    cc_hi,
                    yes1 / n1 - (yes0 + n0 - m0) / n0,
                    (yes1 + n1 - m1) / n1 - yes0 / n0,
                )
            )
    table(
        pd.DataFrame(
            contrasts,
            columns=[
                "subgroup",
                "comparator",
                "at_documented",
                "at_measured",
                "at_randomized",
                "other_documented",
                "other_measured",
                "other_randomized",
                "documented_rd",
                "low",
                "high",
                "observed_case_rd",
                "observed_low",
                "observed_high",
                "missing_worst",
                "missing_best",
            ],
        ),
        "walking_contrasts.csv",
        write,
    )
    # Person-time belongs to the diary contributors, irrespective of completion of walking assessments.
    diary = d.dropna(subset=["years", "falls"]).query("years>0").copy()
    assert (
        diary.falls.ge(0).all() and np.equal(diary.falls, np.floor(diary.falls)).all()
    )
    assert ((diary.falls > 0).astype(int) == diary.faller_code).all()
    groups = {arm: g for arm, g in diary.groupby("arm")}
    fallrows = []
    for arm, g in groups.items():
        fallrows.append(
            (
                arm,
                (d.arm == arm).sum(),
                len(g),
                g.falls.sum(),
                g.years.sum(),
                g.falls.sum() / g.years.sum(),
                (g.falls > 0).sum(),
                (g.falls >= 2).sum(),
                g.falls.max(),
            )
        )
    table(
        pd.DataFrame(
            fallrows,
            columns=[
                "arm",
                "randomized",
                "diary_people",
                "falls",
                "years",
                "falls_per_year",
                "fallers",
                "recurrent_fallers",
                "max_single_person_falls",
            ],
        ),
        "falls_by_arm.csv",
        write,
    )
    rng = np.random.default_rng(391)
    rates = {}
    for arm, g in groups.items():
        ix = rng.integers(len(g), size=(20000, len(g)))
        rates[arm] = g.falls.to_numpy()[ix].sum(axis=1) / g.years.to_numpy()[ix].sum(
            axis=1
        )
    rr_rows = []
    for comp in ["conventional", "usual"]:
        a, b = groups["adaptability"], groups[comp]
        point = (a.falls.sum() / a.years.sum()) / (b.falls.sum() / b.years.sum())
        valid = rates[comp] > 0
        ratios = rates["adaptability"][valid] / rates[comp][valid]
        rr_rows.append(
            (comp, point, *np.quantile(ratios, [0.025, 0.975]), valid.sum(), len(valid))
        )
    table(
        pd.DataFrame(
            rr_rows,
            columns=[
                "comparator",
                "observed_rate_ratio",
                "bootstrap_low",
                "bootstrap_high",
                "finite_replicates",
                "all_replicates",
            ],
        ),
        "fall_comparisons.csv",
        write,
    )


def evaluate(write, separate=False):
    output = "separate/" if separate else ""
    d = (
        pd.read_csv(HERE / "participants.csv")
        .sort_values("person")
        .reset_index(drop=True)
    )
    f = pd.read_csv(HERE / output / "forecasts.csv")
    offers = pd.read_csv(HERE / output / "offers.csv")
    val = f.merge(
        d[["person", "arm", "documented"]], on="person", validate="many_to_one"
    )
    val = val[val.arm == val.option].copy()
    val["sqerr"] = (val.documented - val.probability) ** 2
    scores = []
    for (method, step), g in val.groupby(["method", "updates"]):
        for arm, sub in [("all", g), *((a, g[g.arm == a]) for a in ARMS)]:
            scores.append(
                (
                    method,
                    step,
                    arm,
                    len(sub),
                    sub.documented.mean(),
                    sub.probability.mean(),
                    sub.sqerr.mean(),
                )
            )
    score = pd.DataFrame(
        scores,
        columns=[
            "method",
            "updates",
            "assigned_arm",
            "n",
            "observed",
            "predicted",
            "brier",
        ],
    )
    table(score, output + "model_scores.csv", write)
    mu = (
        f.query("method=='logistic'")
        .pivot(index="person", columns="option", values="probability")
        .loc[d.person, list(ARMS)]
        .to_numpy()
    )
    observed = d.arm.map({a: i for i, a in enumerate(ARMS)}).to_numpy()
    y = d.documented.to_numpy()
    idx = np.arange(len(d))

    def contribution(action):
        matches = action == observed
        ipw = 3 * matches * y
        aipw = mu[idx, action] + 3 * matches * (y - mu[idx, observed])
        return aipw, ipw, matches

    universal = {a: contribution(np.repeat(i, len(d))) for i, a in enumerate(ARMS)}
    policies = []

    def record(method, step, threshold, action):
        aug, ipw, match = contribution(action)
        row = {
            "method": method,
            "updates": step,
            "threshold": threshold,
            "offered_adaptability": (action == 1).sum(),
            "matched": match.sum(),
            "documented_matches": (match * y).sum(),
            "augmented_value": aug.mean(),
            "ipw_value": ipw.mean(),
        }
        for arm in ("conventional", "adaptability"):
            other, other_ipw, _ = universal[arm]
            rd, lo, hi = mean_interval(aug - other, d.group6)
            signed_weight = 3 * (
                (observed == action).astype(int)
                - (observed == ARMS.index(arm)).astype(int)
            )
            unknown_weight = signed_weight * d.fac2.isna().to_numpy()
            row[f"missing_min_ipw_rd_vs_{arm}"] = (
                ipw - other_ipw + np.minimum(0, unknown_weight)
            ).mean()
            row[f"missing_max_ipw_rd_vs_{arm}"] = (
                ipw - other_ipw + np.maximum(0, unknown_weight)
            ).mean()
            row.update(
                {
                    f"rd_vs_{arm}": rd,
                    f"low_vs_{arm}": lo,
                    f"high_vs_{arm}": hi,
                    f"ipw_rd_vs_{arm}": (ipw - other_ipw).mean(),
                }
            )
        policies.append(row)

    for arm in ARMS:
        record("universal_" + arm, 0, np.nan, np.repeat(ARMS.index(arm), len(d)))
    # Exploratory after observing subgroup contrasts. The one missing baseline TMT stays on conventional.
    record(
        "exploratory_tmt_incomplete",
        0,
        np.nan,
        d.tmt_complete.eq(0).to_numpy(dtype=int),
    )
    for (method, step, threshold), g in offers.groupby(
        ["method", "updates", "threshold"]
    ):
        g = g.set_index("person").loc[d.person]
        assert len(g) == len(d) and g.index.is_unique
        record(
            method,
            step,
            threshold,
            g.offer.map({a: i for i, a in enumerate(ARMS)}).to_numpy(),
        )
    policy = pd.DataFrame(policies)
    table(policy, output + "policy_values.csv", write)
    if not separate:
        direct(d, write)
    final = policy.query(
        "method=='primary' and updates==3000 and threshold==0.10"
    ).iloc[0]
    brier = (
        score.query("assigned_arm=='all' and (updates==3000 or updates==0)")
        .set_index("method")
        .brier
    )
    passed = (
        0 < final.offered_adaptability < len(d)
        and min(final.low_vs_conventional, final.low_vs_adaptability) > 0
        and brier.primary < min(brier.frequency, brier.logistic)
    )
    print("Advance individual selection:", bool(passed))
    print(final.to_string())
    print(brier.to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--separate", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.write, a.separate)
