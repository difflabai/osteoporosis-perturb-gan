"""External prediction error, randomized differences, and selective transfusion strategies."""

import argparse
from math import hypot
from statistics import NormalDist

import numpy as np
from scipy.stats import fisher_exact
from statsmodels.stats.proportion import confint_proportions_2indep
from study import ARMS, counts, load, save


def risk_difference(pairs, alpha=0.05):
    (a, n), (b, m) = pairs
    ci = confint_proportions_2indep(
        a, n, b, m, compare="diff", method="newcomb", alpha=alpha
    )
    return {"difference": a / n - b / m, "ci": list(ci)}


def metrics(forecast, observed):
    table = np.array(observed)
    n = table.sum(axis=1)
    measured = table / n[:, None]
    pred = np.array(forecast)
    brier = np.sum(n * (1 + np.sum(pred**2 - 2 * pred * measured, axis=1))) / sum(n)

    def contrast(p):
        delta = p[0] - p[1]
        return np.array([delta[2], -delta[0]])

    delta = contrast(pred)
    error = np.abs(delta - contrast(measured))
    return {
        "brier": float(brier),
        "death_difference": delta[0],
        "composite_difference": delta[1],
        "max_contrast_error": max(error),
        "walking_probability": pred[:, 0].tolist(),
    }


def utility(p, seen=None):
    out = {}
    for w in [0, 0.25, 0.5, 0.75, 1]:
        cost = np.array([0, w, 1])
        expected = p @ cost
        diff = expected[0] - expected[1]
        entry = {
            "liberal_minus_restrictive_loss": diff,
            "benefit_exceeds_five_points": "restrictive"
            if diff > 0.05
            else "liberal"
            if diff < -0.05
            else "neither",
        }
        if seen is not None:
            # Variance of the weighted categorical responses within each arm.
            se = np.sqrt(np.sum((p @ (cost**2) - expected**2) / (seen - 1)))
            entry["ci"] = [diff - 1.95996398454 * se, diff + 1.95996398454 * se]
        out[str(w)] = entry
    return out


def interaction(a, b):
    """Differences within strata and the difference between independent strata."""
    x, y = [risk_difference(pairs) for pairs in (a, b)]
    d = x["difference"] - y["difference"]
    lo = d - hypot(x["difference"] - x["ci"][0], y["ci"][1] - y["difference"])
    hi = d + hypot(x["ci"][1] - x["difference"], y["difference"] - y["ci"][0])
    se = np.sqrt(sum((k / n) * (1 - k / n) / n for k, n in [*a, *b]))
    return {
        "stratum_a": x,
        "stratum_b": y,
        "interaction": d,
        "ci": [lo, hi],
        "wald_p": 2 * NormalDist().cdf(-abs(d / se)),
    }


def policy(a, b, weight):
    # Apply the liberal strategy only to stratum A, at the randomized population mix.
    rate_a, rate_b = [np.array([k / n for k, n in row]) for row in (a, b)]
    base = weight * rate_a + (1 - weight) * rate_b
    selected = weight * rate_a[0] + (1 - weight) * rate_b[1]
    return {
        "liberal_all": base[0],
        "restrictive_all": base[1],
        "liberal_only_a": selected,
        "selective_minus_restrictive": selected - base[1],
    }


def endpoint(arm, outcome):
    if outcome in ("transfused", "units"):
        field = "received" if outcome == "transfused" else "units"
        return np.array([[r[field], r["assessed"]] for r in arm["blood"]])
    if outcome in ("composite60", "death60"):
        field = "dead" if outcome == "death60" else "composite"
        return np.array([[arm["60"][a][field], arm["60"][a]["assessed"]] for a in ARMS])
    return np.array(arm["safety"][outcome])


def analyze():
    trials = load("trials")
    f = trials["focus"]
    c = trials["coronary"]
    n = np.array(f["randomized"])
    table = counts(f["60"])
    assessed = table.sum(axis=1)
    preds = load("forecasts")
    models = {k: metrics(p, table) for k, p in preds.items()}
    primary = models["primary_3000"]
    gates = {
        k: all(primary[k] < models[b][k] for b in ("empirical", "half_count", "pooled"))
        for k in ("brier", "max_contrast_error")
    }
    utility_results = {k: utility(np.array(p)) for k, p in preds.items()}
    utility_results["observed"] = utility(table / assessed[:, None], assessed)
    clinical = {}
    for horizon in ["30", "60"]:
        clinical[horizon] = {
            key: risk_difference(
                [[f[horizon][a][key], f[horizon][a]["assessed"]] for a in ARMS],
                alpha=0.05 if key == "composite" and horizon == "60" else 0.01,
            )
            for key in ("composite", "dependent", "dead")
        }
    composite = table[:, 1:].sum(axis=1)
    missing = n - assessed
    missing_scenarios = [
        risk_difference([(composite[0] + i, n[0]), (composite[1] + j, n[1])])
        for i, j in [(0, missing[1]), (missing[0], 0)]
    ]
    coronary_fraction = sum(c["randomized"]) / sum(n)
    cad = {}
    for outcome in [
        "mi",
        "acs_death",
        "hospital_death",
        "chf",
        "composite60",
        "death60",
        "transfused",
        "units",
    ]:
        all_groups = endpoint(f, outcome)
        with_cad = endpoint(c, outcome)
        other = all_groups - with_cad
        item = {
            "coronary": with_cad.tolist(),
            "other": other.tolist(),
            "policy": policy(with_cad, other, coronary_fraction),
        }
        if outcome != "units":
            item["effects"] = interaction(with_cad, other)
            item["selective_minus_restrictive_ci"] = (
                coronary_fraction * np.array(item["effects"]["stratum_a"]["ci"])
            ).tolist()
        cad[outcome] = item
    (a, na), (b, nb) = cad["mi"]["coronary"]
    cad["mi"]["coronary_fisher_p"] = fisher_exact([[a, na - a], [b, nb - b]]).pvalue
    tr = trials["trife"]
    frail = {}
    for key in ("death_30", "death_90", "barthel_independent_or_moderately_dependent"):

        def pairs(group, outcome):
            return list(zip(tr[group][outcome], tr[group]["n"], strict=True))

        a, b = pairs("nursing", key), pairs("sheltered", key)
        frail[key] = {
            "all": risk_difference(pairs("all", key)),
            "effects": interaction(a, b),
            "policy": policy(a, b, sum(tr["nursing"]["n"]) / sum(tr["all"]["n"])),
        }
    return {
        "models": models,
        "primary_beats_all": gates,
        "utility_loss": utility_results,
        "focus_outcomes": clinical,
        "focus_missing_composite_scenarios": missing_scenarios,
        "coronary": cad,
        "trife": frail,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    save("results", analyze(), p.parse_args().write)
