"""Compare predictions across BMD strata and estimate the trial policy contrasts."""

import argparse
import hashlib
import json
from math import sqrt
from statistics import NormalDist

import numpy as np
from data import ARMS, ROOT, STRATA, record

VARIANTS = ("primary", "challenger")
THRESHOLD = 0.03


def load_curves(stratum):
    raw = (ROOT / "sources" / f"{stratum}.json").read_bytes()
    data = json.loads(raw)["arms"]
    risks = np.array([data[a]["km_risk"] for a in ARMS])
    at_risk = np.array([data[a]["at_risk"] for a in ARMS])
    return risks, at_risk, hashlib.sha256(raw).hexdigest()


def predictions(source):
    risks, _, digest = load_curves(source)
    empirical = risks[:, 2::2]
    out = {
        "arm_km": empirical,
        "equal_arms": np.repeat(empirical.mean(axis=0, keepdims=True), 2, axis=0),
    }
    for variant in VARIANTS:
        draws = []
        for seed in (22, 251):
            fit = json.loads(
                (ROOT / "fits" / f"{source}-{variant}-{seed}.json").read_text()
            )
            if (
                fit["stratum"],
                fit["variant"],
                fit["seed"],
                fit["training_sha256"],
                fit["draws_per_arm"],
            ) != (source, variant, seed, digest, 4096):
                raise ValueError("Unexpected source fit")
            counts = np.array(fit["draw_counts"])
            if (
                counts.shape != (2, 4)
                or min(counts.ravel()) < 0
                or any(counts.sum(axis=1) != 4096)
            ):
                raise ValueError("Invalid event-time distribution")
            draws.append(np.cumsum(counts[:, :3], axis=1) / 4096)
        out[variant] = np.mean(draws, axis=0)
    return out


def variance_bounds(risks, at_risk):
    # d/[r(r-d)] <= -log(1-d/r)/(r-d). The printed risk set may
    # precede failures exactly on the landmark. Multiply it by the whole
    # interval survival ratio to bound the post-failure denominator below.
    survival = 1 - risks
    survival_ratios = survival[:, 1:] / survival[:, :-1]
    hazards = -np.log(survival_ratios)
    post_failure_lower = at_risk[:, 1:] * survival_ratios
    return survival[:, -1] ** 2 * (hazards / post_failure_lower).sum(axis=1)


def interval(estimate, variance):
    half = NormalDist().inv_cdf(0.975) * sqrt(variance)
    return [estimate - half, estimate + half]


def evaluate():
    strata = {}
    predictions_by_source = {s: predictions(s) for s in STRATA}
    scores = {}
    n_all = 0
    for held, source in (STRATA, STRATA[::-1]):
        risks, at_risk, _ = load_curves(held)
        obs = risks[:, 2::2]
        n = at_risk[:, 0]
        n_all += int(n.sum())
        effect = float(obs[0, -1] - obs[1, -1])
        var = float(variance_bounds(risks, at_risk).sum())
        forecasts = {}
        for name, forecast in predictions_by_source[source].items():
            benefit = float(forecast[0, -1] - forecast[1, -1])
            loss = obs * (1 - forecast) ** 2 + (1 - obs) * forecast**2
            scores[name] = scores.get(name, 0.0) + float((n[:, None] * loss).sum() / 3)
            forecasts[name] = {
                "randomized_arms_by_year": forecast.tolist(),
                "benefit": benefit,
                "signed_benefit_error": benefit - effect,
                "absolute_benefit_error": abs(benefit - effect),
            }
        strata[held] = {
            "n": int(n.sum()),
            "risk_at_36_months": obs[:, -1].tolist(),
            "benefit": effect,
            "variance_upper": var,
            "approximate_95pct_interval": interval(effect, var),
            "forecasts_trained_in_other_stratum": forecasts,
        }
    rules = {
        "both": [True, True],
        "lower_only": [False, True],
        "neither": [False, False],
    }
    for name in scores:
        rules[name] = [
            strata[s]["forecasts_trained_in_other_stratum"][name]["benefit"]
            >= THRESHOLD
            for s in STRATA
        ]
    policies = {}
    for name, offer in rules.items():
        risk, proportion = 0, 0
        for s, treated in zip(STRATA, offer, strict=True):
            w = strata[s]["n"] / n_all
            risk += w * strata[s]["risk_at_36_months"][int(treated)]
            proportion += w * treated
        policies[name] = {
            "offer_normal_then_lower": offer,
            "proportion_offered": proportion,
            "expected_first_fractures_per_1000": 1000 * risk,
        }
    normal, lower = [strata[s] for s in STRATA]
    interaction = normal["benefit"] - lower["benefit"]
    return {
        "strata": strata,
        "landmark_brier": {k: v / n_all for k, v in scores.items()},
        "benefit_difference_normal_minus_lower": interaction,
        "approximate_95pct_interaction_interval": interval(
            interaction, normal["variance_upper"] + lower["variance_upper"]
        ),
        "extra_fractures_per_1000_lower_only_vs_both": {
            "estimate": 1000 * normal["n"] / n_all * normal["benefit"],
            "approximate_95pct_interval": [
                1000 * normal["n"] / n_all * limit
                for limit in normal["approximate_95pct_interval"]
            ],
        },
        "minimum_benefit_for_model_rule": THRESHOLD,
        "policies": policies,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record(ROOT / "results.json", evaluate(), p.parse_args().write)
