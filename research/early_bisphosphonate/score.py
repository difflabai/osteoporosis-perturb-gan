"""Evaluate the held-out alendronate arm and quantify healing and function."""

import argparse
from math import hypot, sqrt
from statistics import NormalDist, mean

from scipy.stats import t
from study import load, record, states

Z = NormalDist().inv_cdf(0.975)


def wilson(k, n):
    p = k / n
    center = (p + Z**2 / (2 * n)) / (1 + Z**2 / n)
    half = Z * sqrt(p * (1 - p) / n + Z**2 / (4 * n * n)) / (1 + Z**2 / n)
    return center - half, center + half


def difference(a, b):
    p, q = a[0] / a[1], b[0] / b[1]
    low, hi = wilson(*a)
    lower, upper = wilson(*b)
    return [p - q, p - q - hypot(p - low, upper - q), p - q + hypot(hi - p, q - lower)]


def brier(counts, pred):
    low, partial, full = counts
    p = pred["three_or_more"]
    return (
        low * pred["below_three"] ** 2 + partial * p**2 + full * (1 - p) ** 2
    ) / sum(counts)


def score():
    pred = load("forecasts.json")["by_week"]
    data = load("outcomes.json")
    doses = ["alendronate", "placebo"]
    Ns = [data["randomized"][k] for k in doses]
    effects = {}
    scores = {}
    for wk, arms in data["visits"].items():
        obs = [[arms[a]["union"], arms[a]["assessed"]] for a in doses]
        extreme_pairs = []
        for worse in (True, False):
            tmp = [
                [k + (N - n if higher else 0), N]
                for (k, n), N, higher in zip(obs, Ns, [not worse, worse], strict=True)
            ]
            extreme_pairs.append(difference(*tmp))
        effects[wk] = {
            "observed_rd_and_95ci": difference(*obs),
            "missingness_only_rd": [r[0] for r in extreme_pairs],
            "sampling_and_missingness_sensitivity": [
                extreme_pairs[0][1],
                extreme_pairs[1][2],
            ],
        }
        a = arms["alendronate"]
        if wk == "4":
            high = sum(a["cortices"][3:])
            known_n = sum(a["cortices"])
            if a["assessed"] - known_n != 1:
                raise ValueError("Expected one unclassified cortex count")
            cases = [
                [known_n - high, high - (a["union"] - miss), a["union"] - miss]
                for miss in [0, 1]
            ]
        else:
            cases = [states(a)]
        scores[wk] = [
            {m: brier(c, p) for m, p in pred[wk]["conditional_union"].items()}
            for c in cases
        ]
    average = {
        m: mean(scores[k][0][m] for k in ["2", "6", "8"]) for m in scores["6"][0]
    }
    simple = set(average) - {"primary", "challenger"}
    advance = all(
        row["primary"] < min(row[m] for m in simple)
        for row in [average, scores["6"][0]]
    )
    external = {}
    for group, counts in data["shoulder_first_bridge_6_and_10_weeks"].items():
        rate = counts[0] / sum(counts)
        external[group] = {
            "actual": rate,
            "absolute_errors": {
                m: {k: abs(v - rate) for k, v in estimates.items()}
                for m, estimates in pred["6"]["marginal"].items()
            },
        }
    dash = data["week26_means_sd"]["DASH score"]
    a, b = [mu for mu, sd in dash]
    var = [sd**2 / n for (_, sd), n in zip(dash, [198, 182], strict=True)]
    df = sum(var) ** 2 / sum(
        v * v / (n - 1) for v, n in zip(var, [198, 182], strict=True)
    )
    margin = t.ppf(0.975, df) * sqrt(sum(var))
    # With monotone biological union, the least time unhealed between
    # snapshots uses the upper union count at each interval's right end.
    # The greatest time uses the lower union count at its left end.
    time_bounds = {}
    for arm, n in zip(doses, Ns, strict=True):
        visits = [data["visits"][w][arm] for w in ["2", "4", "6", "8"]]
        minimum = 14 * sum(v["assessed"] - v["union"] for v in visits[1:]) / n
        maximum = 14 * sum(n - v["union"] for v in visits[:-1]) / n
        time_bounds[arm] = [minimum, maximum]
    time_bounds["treated_minus_placebo_days"] = [
        time_bounds["alendronate"][0] - time_bounds["placebo"][1],
        time_bounds["alendronate"][1] - time_bounds["placebo"][0],
    ]
    return {
        "randomized_union": effects,
        "restricted_days_unhealed_weeks_2_to_8": time_bounds,
        "brier": scores,
        "equal_visit_brier": average,
        "advance_primary": advance,
        "external_shoulder": external,
        "week26_dash_mean_difference_and_ci": [a - b, a - b - margin, a - b + margin],
        "malunion_rd_and_ci": difference(*[data["malunion"][k] for k in doses]),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record("results.json", score(), p.parse_args().write)
