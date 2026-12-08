"""Count clinically relevant spine findings in reserved people and audit the imaging workload."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from inputs import HERE, baseline, readings, release, save
from priorities import BASE, PRIMARY, allocation
from score import coverage
from sklearn.metrics import roc_auc_score


def audit(d, name):
    known = d.resolved
    return {
        "group": name,
        "n": len(d),
        "resolved": known.sum(),
        "all_13_valid": d.valid_levels.eq(13).sum(),
        "no_valid_levels": d.valid_levels.eq(0).sum(),
        "unresolved": (~known).sum(),
        "confirmed": d.positive.sum(),
        "severe": d.max_observed_grade.eq(3).sum(),
        "multiple": d.confirmed_levels.ge(2).sum(),
        "grade_one_highest_observed": d.max_observed_grade.eq(1).sum(),
    }


def evaluate(cache, write):
    all_target = baseline(cache).loc[lambda t: t.reserved].copy()
    all_target = all_target.join(readings(cache, all_target.index))
    f = pd.read_csv(HERE / "priorities.csv")
    ids = f.loc[f.method == PRIMARY, "SEQN"]
    target = all_target.loc[ids].copy()
    assert (
        len(target) == len(set(ids))
        and target[["age", "neck", "hip", "major", "loss_cm"]].notna().all().all()
    )
    low = target.neck.gt(0.577) & target.hip.lt(3) & target.major.lt(20)
    audit_rows = [
        audit(t, name)
        for name, t in [
            ("all_prior_eligible", all_target),
            ("priority_cohort", target),
            ("outside_priority_cohort", all_target[~all_target.index.isin(ids)]),
            ("prior_ost_early", all_target[all_target.old_cutoff.eq(1)]),
            ("prior_ost_later", all_target[all_target.old_cutoff.eq(0)]),
            ("all_valid_neck_above_cutoff", all_target[all_target.neck.gt(0.577)]),
            (
                "all_valid_neck_at_or_below_cutoff",
                all_target[all_target.neck.le(0.577)],
            ),
            ("no_valid_neck", all_target[all_target.neck.isna()]),
            ("priority_neck_above_cutoff", target[target.neck.gt(0.577)]),
            ("below_imaging_review_cutoffs", target[low]),
            ("age_at_least_70", target[target.age.ge(70)]),
            ("height_loss_over_4cm", target[target.loss_cm.gt(4)]),
            ("either_age_or_height", target[target.age.ge(70) | target.loss_cm.gt(4)]),
            (
                "neither_age_nor_height",
                target[target.age.lt(70) & target.loss_cm.le(4)],
            ),
        ]
    ]
    save(pd.DataFrame(audit_rows), "case_audit.csv", write)
    y = target.positive.to_numpy()
    known = target.resolved.to_numpy()
    methods = [*BASE, PRIMARY]
    ranks = f.pivot(index="SEQN", columns="method", values="score").loc[ids]
    weights = f.pivot(index="SEQN", columns="method", values="quarter").loc[ids]
    rows = []
    for method, g in f.groupby("method", sort=False):
        g = g.set_index("SEQN").loc[ids]
        for cap, v, mask in [
            ("quarter", g.quarter, np.ones(len(ids), bool)),
            ("half", g.half, np.ones(len(ids), bool)),
            ("all", np.ones(len(ids)), np.ones(len(ids), bool)),
            ("lower_risk_quarter", g.lower_risk_quarter, low.to_numpy()),
        ]:
            w = np.asarray(v)[mask]
            n = known[mask]
            e = y[mask]
            hit = w @ e
            miss = (1 - w) @ e
            detail = (
                coverage(w, e, n)
                if e.any()
                else {
                    "coverage": np.nan,
                    "coverage_min": np.nan,
                    "coverage_max": np.nan,
                }
            )
            rows.append(
                {
                    "method": method,
                    "capacity": cap,
                    "eligible": mask.sum(),
                    "slots": w.sum(),
                    "confirmed_found": hit,
                    "confirmed_missed": miss,
                    "unresolved_selected": w @ (~n),
                    "max_missed_if_unresolved_positive": miss + (1 - w) @ (~n),
                    "severe_found": w
                    @ target.max_observed_grade.eq(3).to_numpy()[mask],
                    "multiple_found": w
                    @ target.confirmed_levels.ge(2).to_numpy()[mask],
                    **{
                        k: detail[k]
                        for k in ["coverage", "coverage_min", "coverage_max"]
                    },
                }
            )
    save(pd.DataFrame(rows), "yield.csv", write)
    roc = []
    for method in ranks:
        pred = ranks[method].to_numpy()[known]
        row = {
            "method": method,
            "n_resolved": known.sum(),
            "observed_positive_rate": y[known].mean(),
            "auc": roc_auc_score(y[known], pred)
            if len(np.unique(y[known])) == 2
            else np.nan,
        }
        if method not in ["age", "height_loss", "neck", "hip_frax", "major_frax"]:
            row.update(
                mean_probability=pred.mean(), brier=np.mean((pred - y[known]) ** 2)
            )
        roc.append(row)
    save(pd.DataFrame(roc), "accuracy.csv", write)
    rng = np.random.default_rng(82317)
    estimates = []
    for _ in range(3000):
        counts = np.bincount(rng.integers(len(ids), size=len(ids)), minlength=len(ids))
        hit = np.array(
            [allocation(ranks[m], len(ids) // 4, counts) @ y for m in methods]
        )
        estimates.append(hit[-1] - hit[:-1])
    ci = np.quantile(estimates, [0.025, 0.975], axis=0)
    paired = []
    for i, m in enumerate(BASE):
        diff = (weights[PRIMARY] - weights[m]).to_numpy()
        pt = diff @ y
        paired.append(
            {
                "baseline": m,
                "additional_confirmed": pt,
                "low": ci[0, i],
                "high": ci[1, i],
                "min_difference_unknown": pt + np.minimum(diff[~known], 0).sum(),
                "max_difference_unknown": pt + np.maximum(diff[~known], 0).sum(),
            }
        )
    save(pd.DataFrame(paired), "paired.csv", write)
    # Both published FRAX scenarios were generated without using the target scan.
    # Only after scoring, use the fracture-present scenario for confirmed cases.
    alt = release(cache, "DXXFRX_H").reindex(ids)
    pos = target[target.positive].copy()
    pos["updated_hip"] = alt.DXXFRAX1
    pos["updated_major"] = alt.DXXFRAX2
    save(
        pos[
            [
                "age",
                "neck",
                "loss_cm",
                "reported_adult_fracture",
                "hip",
                "major",
                "updated_hip",
                "updated_major",
                "confirmed_levels",
                "max_observed_grade",
            ]
        ].reset_index(),
        "confirmed_findings.csv",
        write,
    )
    old = pos.hip.ge(3) | pos.major.ge(20)
    new = pos.updated_hip.ge(3) | pos.updated_major.ge(20)
    export = [
        {
            "confirmed": len(pos),
            "previously_below_both": (~old).sum(),
            "newly_over_either": (~old & new).sum(),
            "still_below_both": (~new).sum(),
            "already_over_either": old.sum(),
            "no_adult_fracture_report": pos.reported_adult_fracture.eq(2).sum(),
            "above_neck_and_below_both": (pos.neck.gt(0.577) & ~old).sum(),
        }
    ]
    save(pd.DataFrame(export), "review_thresholds.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
