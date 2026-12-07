"""Compare absolute effects, forecast errors, scheduling scenarios and audit units."""

import argparse
import csv
import json

import numpy as np
from forecast import ROOT, archive, forecasts
from scipy.stats import fisher_exact
from statsmodels.stats.proportion import confint_proportions_2indep
from wait import estimate


def comparison(n, e):
    n = np.array(n)
    e = np.array(e)
    p = e / n
    ci = confint_proportions_2indep(
        e[1], n[1], e[0], n[0], method="newcomb", compare="diff"
    )
    return {
        "n": n.tolist(),
        "people": e.tolist(),
        "risk": p.tolist(),
        "difference": float(p[1] - p[0]),
        "ci95": list(ci),
        "fisher_p": float(fisher_exact(np.column_stack((e, n - e))).pvalue),
    }


def brier(counts, probs):
    probs = np.asarray(probs)
    if probs.shape[1] == 2:
        p = probs[:, 1]
        return float(((1 - p) ** 2 @ counts[:, 1] + p**2 @ counts[:, 0]) / counts.sum())
    loss = 1 + np.square(probs).sum(axis=1)[:, None] - 2 * probs
    return float((counts * loss).sum() / counts.sum())


def us():
    with (ROOT / "medicare.csv").open() as f:
        rows = list(csv.DictReader(f))
    n = np.array([[int(r[a + "_n"]) for a in ("routine", "operated")] for r in rows])
    assert n.sum(axis=0).tolist() == [702831, 410809]
    ageweights = n.sum(axis=1) / n.sum()
    result = {}
    for endpoint in ["hip", "any"]:
        cases = np.array(
            [
                [int(r[a + "_" + endpoint]) for a in ("routine", "operated")]
                for r in rows
            ]
        )
        age_rates = cases / n
        result[endpoint] = {
            "events": cases.sum(axis=0).tolist(),
            "crude": (cases.sum(axis=0) / n.sum(axis=0)).tolist(),
            "pooled_age_standard": (ageweights @ age_rates).tolist(),
            "difference_per_1000_by_age": (
                1000 * (age_rates[:, 1] - age_rates[:, 0])
            ).tolist(),
        }
    return result


def calculate():
    fc = forecasts()
    uk2 = json.loads((ROOT / "second_eye.json").read_text())
    au = json.loads((ROOT / "cohort.json").read_text())
    with (ROOT / "development.csv").open() as f:
        rows = list(csv.DictReader(f))
    n1 = np.array([int(r["n"]) for r in rows])
    n2 = np.array(uk2["randomized"])
    freqs1 = np.array([[int(r[c]) for c in ("zero", "one", "recurrent")] for r in rows])
    any1 = freqs1[:, 1:].sum(axis=1)
    any2 = np.array(uk2["any_fall"])
    rep2 = np.array(uk2["recurrent"])
    freqs2 = np.column_stack((n2 - any2, any2 - rep2, rep2))
    fractures2 = np.array(uk2["people_fractured"])
    fx2 = np.column_stack((n2 - fractures2, fractures2))
    trials = {}
    for name, n, any_fall, rep, fx in [
        (
            "first_eye",
            n1,
            any1,
            freqs1[:, 2],
            np.array([int(r["fracture"]) for r in rows]),
        ),
        ("second_eye", n2, any2, rep2, fractures2),
    ]:
        trials[name] = {
            k: comparison(n, y)
            for k, y in [("any_fall", any_fall), ("recurrent", rep), ("fracture", fx)]
        }
    # Model scores weight people once per endpoint. UK's two trials partly overlap.
    scores = {}
    for name, p in fc["group_probabilities"]["falls"].items():
        fx = np.array(fc["group_probabilities"]["fracture"][name])
        p = np.asarray(p)
        scores[name] = {
            "fall_brier": brier(freqs2, p),
            "fracture_brier": brier(fx2, fx),
            "fracture_effect": float(fx[1, 1] - fx[0, 1]),
            "fracture_effect_error": abs(
                fx[1, 1] - fx[0, 1] - trials["second_eye"]["fracture"]["difference"]
            ),
            "recurrent_effect": float(p[1, 2] - p[0, 2]),
        }
    advance = all(
        scores["primary"][b] <= scores[ref][b] - 0.005
        for b in ["fall_brier", "fracture_brier"]
        for ref in ["empirical", "equal_risk"]
    ) and all(
        scores["primary"]["fracture_effect_error"]
        < scores[ref]["fracture_effect_error"]
        for ref in ["empirical", "equal_risk"]
    )
    rate_scores = {}
    for subset in ["annual_adjusted", "complete_subset_adjusted"]:
        rates = np.array([v[0] for v in au[subset]])
        rate_scores[subset] = {}
        for name, ratio in fc["rate_proxies"].items():
            pred = rates[:-1] * ratio
            errors = np.abs(pred - rates[1:])
            rate_scores[subset][name] = {
                "predicted": pred.tolist(),
                "errors": errors.tolist(),
                "mean_error": errors.mean(),
            }
    scenario = estimate("second", 100, 365.25 / 2, au["annual_adjusted"][1][0])
    audit = {
        "reported_events": 352,
        "one_year_max_implied_by_printed_rates": float(
            n1 @ np.array([1.525, 1.005]) * 365.25 / 1000
        ),
        "minimum_mean_followup_days_at_larger_rounded_rate": 352000
        / (1.525 * n1.sum()),
        "one_year_mean_events_from_companion": float(n1 @ np.array([1.390, 0.934])),
        "estimated_mean_falls_beyond_first_per_assigned": [
            float(r["mean_falls"]) - a / n
            for r, a, n in zip(rows, any1, n1, strict=True)
        ],
    }
    return {
        "uk_comparisons": trials,
        "second_eye_forecast_scores": scores,
        "advance": bool(advance),
        "australian_rate_forecasts": rate_scores,
        "source_units": audit,
        "six_month_falls_averted_per_100_uk_point_and_limits": [
            scenario["falls_averted_point"],
            *scenario["falls_averted_range_from_trial_ratio"],
        ],
        "us_age_standardization": us(),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    archive("results.json", calculate(), args.write)
