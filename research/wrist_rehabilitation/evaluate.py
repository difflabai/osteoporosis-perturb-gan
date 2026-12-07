"""Estimate clinical effects and score the frozen predictions on each assigned treatment."""

import argparse
import csv
import json
from math import sqrt

import numpy as np
import statsmodels.api as sm
from data import ARMS, ROOT, record, rows
from predict import MODELS
from scipy.stats import t
from statsmodels.stats.proportion import confint_proportions_2indep


def paired_summary(value):
    value = np.asarray(value)
    mean = float(value.mean())
    half = t.ppf(0.975, len(value) - 1) * value.std(ddof=1) / sqrt(len(value))
    return {"estimate": mean, "interval_95": [mean - half, mean + half]}


def welch(means, sd, n):
    variance = np.square(sd) / n
    df = variance.sum() ** 2 / ((variance**2 / (n - 1)).sum())
    gap = means[1] - means[0]
    half = t.ppf(0.975, df) * sqrt(variance.sum())
    return {"estimate": gap, "interval_95": [gap - half, gap + half]}


def adjust(y, design, index, sign=-1):
    fit = sm.OLS(y, design).fit(cov_type="HC3", use_t=True)
    ci = fit.conf_int()[index] * sign
    return {
        "estimate": float(sign * fit.params[index]),
        "interval_95": sorted(ci.tolist()),
    }


def clinical(data, arm, reported):
    def col(key):
        return np.array([float(v[key]) for v in data])

    n = np.bincount(arm)
    audit = {}
    summary = {}
    for measure, ref in reported[
        "published_baseline_final_improvement_mean_sd"
    ].items():
        pre, post = col(measure + "_before"), col(measure + "_after")
        benefit = post - pre if measure in ("extension", "flexion") else pre - post
        observed = np.asarray(
            [
                [
                    [v[arm == a].mean(), v[arm == a].std(ddof=1)]
                    for v in (pre, post, benefit)
                ]
                for a in (0, 1)
            ]
        )
        difference = observed - np.asarray(ref)
        audit[measure] = {
            "workbook": observed.tolist(),
            "workbook_minus_table": difference.tolist(),
            "matching_means_of_six": int(
                (np.abs(difference[:, :, 0]) <= 0.005001).sum()
            ),
            "matching_sds_of_six": int((np.abs(difference[:, :, 1]) <= 0.005001).sum()),
        }
        summary[measure] = {
            "change_benefit": welch(observed[:, 2, 0], observed[:, 2, 1], n),
            "article_change_benefit": welch(
                np.asarray(ref)[:, 2, 0], np.asarray(ref)[:, 2, 1], n
            ),
        }
    x, y = col("dash_before"), col("dash_after")
    pain0, pain1 = col("pain_before"), col("pain_after")
    centered = x - x.mean()
    base = np.column_stack((np.ones(len(x)), centered, arm))
    plus = np.column_stack((base, centered * arm))
    summary["baseline_adjusted_dash_benefit"] = adjust(y, base, 2)
    summary["dash_interaction_per_10_baseline_points"] = adjust(y, plus, 3, -10)
    summary["dash_interaction_model_at_mean_baseline"] = adjust(y, plus, 2)
    summary["adjusted_for_reported_days_pain_age"] = adjust(
        y, np.column_stack((base, col("reported_days"), pain0, col("age"))), 2
    )
    summary["baseline_adjusted_pain_benefit"] = adjust(
        pain1, np.column_stack((np.ones(len(x)), pain0, arm)), 2
    )
    summary["baseline_dash_overlap"] = [
        max(x[arm == a].min() for a in (0, 1)),
        min(x[arm == a].max() for a in (0, 1)),
    ]
    summary["baseline_dash_mean"] = x.mean()
    criteria = {
        "function_gain_10": x - y >= 10,
        "pain_gain_2": pain0 - pain1 >= 2,
        "both": (x - y >= 10) & (pain0 - pain1 >= 2),
    }
    for key, ok in criteria.items():
        k = np.bincount(arm, weights=ok).astype(int)
        ci = confint_proportions_2indep(k[1], n[1], k[0], n[0], method="newcomb")
        summary[key] = {
            "counts": k.tolist(),
            "difference": float(k[1] / n[1] - k[0] / n[0]),
            "interval_95": list(ci),
        }
    # Sensitivity only, without claiming which records were registered. For equal arm sizes,
    # the minimum between-arm gain keeps the lowest gains on CKC and the highest on control.
    gain = [np.sort((x - y)[arm == a]) for a in (0, 1)]
    summary["if_ten_unknown_per_arm_change_difference"] = [
        gain[1][:10].mean() - gain[0][-10:].mean(),
        gain[1][-10:].mean() - gain[0][:10].mean(),
    ]
    return summary, audit


def forecast_matrix(data):
    with (ROOT / "predictions.csv").open() as f:
        pred = list(csv.DictReader(f))
    keys = {(v["record"], v["model"]): v for v in pred}
    if len(keys) != len(pred) or len(keys) != len(MODELS) * len(data):
        raise ValueError("Incomplete or repeated participant predictions")
    result = {}
    for model in MODELS:
        rows = [keys[(d["record"], model)] for d in data]
        if any(r["fold"] != d["fold"] for d, r in zip(data, rows, strict=True)):
            raise ValueError("Fold mismatch")
        result[model] = np.array(
            [[float(r["conventional_dash"]), float(r["added_ckc_dash"])] for r in rows]
        )
    return result


def evaluate():
    data = rows()
    x = np.array([float(d["dash_before"]) for d in data])
    y = np.array([float(d["dash_after"]) for d in data])
    arm = np.array([ARMS.index(d["arm"]) for d in data])
    published = json.loads((ROOT / "published.json").read_text())
    effects, audit = clinical(data, arm, published)
    preds = forecast_matrix(data)
    calibrated = json.loads((ROOT / "calibrated_forecasts.json").read_text())
    preds["calibrated_primary"] = np.array([calibrated[r["record"]] for r in data])
    idx = np.arange(len(data))
    errors = {k: np.abs(p[idx, arm] - y) for k, p in preds.items()}
    baseline = min(MODELS[:4], key=lambda k: errors[k].mean())
    scores = {}
    for k, e in errors.items():
        preds_gain = preds[k][:, 0] - preds[k][:, 1]
        scores[k] = {
            "mae": e.mean(),
            "rmse": np.sqrt((e**2).mean()),
            "mean_benefit_forecast": preds_gain.mean(),
            "range_benefit_forecast": [preds_gain.min(), preds_gain.max()],
            "mae_by_arm": [e[arm == a].mean() for a in (0, 1)],
            "mae_minus_best_simple": paired_summary(e - errors[baseline]),
        }
    # Fair comparison: the same nuisance estimator evaluates every policy. Every nuisance
    # forecast and policy decision was obtained without that patient's outcome.
    mu = preds["common_slope"]
    scores_policy = {}
    for burden in (0, 5, 10):
        rules = {k: (p[:, 0] - p[:, 1] >= burden).astype(int) for k, p in preds.items()}
        rules.update(
            all_conventional=np.zeros(len(y), dtype=int),
            all_added_ckc=np.ones(len(y), dtype=int),
        )
        loss = {
            k: mu[idx, d] + 2 * (arm == d) * (y - mu[idx, arm]) + burden * d
            for k, d in rules.items()
        }
        best = min(("all_conventional", "all_added_ckc"), key=lambda k: loss[k].mean())
        tmp = {}
        for key, d in rules.items():
            tmp[key] = {
                "assigned_addon": int(d.sum()),
                "estimated_loss": loss[key].mean(),
                "loss_minus_all_conventional": paired_summary(
                    loss[key] - loss["all_conventional"]
                ),
                "loss_minus_all_added_ckc": paired_summary(
                    loss[key] - loss["all_added_ckc"]
                ),
            }
        scores_policy[str(burden)] = {"best_fixed": best, "rules": tmp}
    return {
        "recovery": effects,
        "source_audit": audit,
        "forecast_scores": scores,
        "best_simple_by_mae": baseline,
        "policy_at_addon_burden": scores_policy,
        "starting_score_by_arm": [
            [x[arm == a].min(), x[arm == a].max()] for a in (0, 1)
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    record(ROOT / "results.json", evaluate(), parser.parse_args().write)
