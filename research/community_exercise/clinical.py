"""Compute trial-level absolute effects, follow-up bounds and exploratory drug-count contrasts."""

import argparse
import json
from itertools import product
from pathlib import Path

import numpy as np
from scipy.stats import chi2, fisher_exact
from statsmodels.stats.proportion import confint_proportions_2indep

ROOT = Path(__file__).resolve().parent


def benefit(control, n_control, exercise, n_exercise):
    lo, hi = confint_proportions_2indep(
        control, n_control, exercise, n_exercise, method="newcomb", compare="diff"
    )
    return {
        "fewer_per_100": 100 * (control / n_control - exercise / n_exercise),
        "newcombe_95_per_100": [100 * lo, 100 * hi],
    }


def missing_score_sensitivity(data, forecasts):
    # Incomplete follow-up can add a first fall, a repeat, both, or neither.
    # Placement among existing categories is unknown. Each arm has ample people
    # with zero and one recorded fall to realize these endpoint increments.
    arms = [data[k] for k in ("tai_chi", "stretch")]
    n = np.array([a["n"] for a in arms])
    m = n - np.array([a["complete_fall_followup"] for a in arms])
    counts = np.array(
        [[sum(a["fall_counts"][1:]), sum(a["fall_counts"][2:])] for a in arms]
    )
    wins = set()
    for increments in product(
        range(m[0] + 1), range(m[0] + 1), range(m[1] + 1), range(m[1] + 1)
    ):
        y = counts + np.reshape(increments, (2, 2))
        losses = {}
        for method, prob in forecasts.items():
            p = np.array([[sum(row[1:]), sum(row[2:])] for row in prob])
            brier = float(
                np.sum(y * (1 - p) ** 2 + (n[:, None] - y) * p**2) / (2 * sum(n))
            )
            rd_error = abs((p[1, 1] - p[0, 1]) - (y[1, 1] / n[1] - y[0, 1] / n[0]))
            losses[method] = (brier, rd_error)
        wins.add(tuple(min(losses, key=lambda k: losses[k][j]) for j in (0, 1)))
    return sorted([list(pair) for pair in wins])


def calculate():
    data = json.loads((ROOT / "trials.json").read_text())
    ore = data["oregon"]
    treated = ore["tai_chi"]
    results = {}
    for comparator in ("stretch", "multimodal"):
        control = ore[comparator]
        comparisons = {}
        for key, cut in (("any", 1), ("recurrent", 2)):
            yc = sum(control["fall_counts"][cut:])
            yt = sum(treated["fall_counts"][cut:])
            point = benefit(yc, control["n"], yt, treated["n"])
            diff = point["fewer_per_100"]
            point["bounds_if_partial_followup_adds_cases"] = [
                diff
                - 100
                * (treated["n"] - treated["complete_fall_followup"])
                / treated["n"],
                diff
                + 100
                * (control["n"] - control["complete_fall_followup"])
                / control["n"],
            ]
            comparisons[key] = point
        results[comparator] = comparisons
    c, t = data["kuopio"]["control"], data["kuopio"]["combined_exercise"]
    fin = {
        k: benefit(c[k], c["n"], t[k], t["n"])
        for k in ("any_fall", "any_injury", "any_fracture")
    }
    fin["fisher_p_any_fracture"] = float(
        fisher_exact(
            [
                [c["any_fracture"], c["n"] - c["any_fracture"]],
                [t["any_fracture"], t["n"] - t["any_fracture"]],
            ]
        ).pvalue
    )
    fin["fewer_first_falls"] = c["any_fall"] - t["any_fall"]
    fin["fewer_falls_after_first"] = (c["total_falls"] - t["total_falls"]) - fin[
        "fewer_first_falls"
    ]
    groups = {}
    effects = []
    variances = []
    for label, arms in data["kuopio_medication_groups"].items():
        control, exercise = arms["control"], arms["exercise"]
        yc, nc = control["women_with_fracture"], control["fracture_n"]
        yt, nt = exercise["women_with_fracture"], exercise["fracture_n"]
        item = benefit(yc, nc, yt, nt)
        item["falls_averted_per_1000_person_years"] = (
            control["falls_per_1000_person_years"]
            - exercise["falls_per_1000_person_years"]
        )
        effects.append(yc / nc - yt / nt)
        variances.append(
            (yc / nc) * (1 - yc / nc) / nc + (yt / nt) * (1 - yt / nt) / nt
        )
        groups[label] = item
    weights = 1 / np.array(variances)
    q = float(
        sum(weights * (np.array(effects) - np.average(effects, weights=weights)) ** 2)
    )
    for arm, total in [("exercise", t), ("control", c)]:
        assert (
            sum(
                s[arm]["women_with_fracture"]
                for s in data["kuopio_medication_groups"].values()
            )
            == total["any_fracture"]
        )
        assert (
            sum(
                s[arm]["fall_events"] for s in data["kuopio_medication_groups"].values()
            )
            == total["total_falls"]
        )
    return {
        "oregon": results,
        "best_by_score_and_benefit_across_partial_outcomes": missing_score_sensitivity(
            ore, json.loads((ROOT / "forecasts.json").read_text())["probabilities"]
        ),
        "kuopio": fin,
        "medication_groups": groups,
        "exploratory_fracture_risk_difference_heterogeneity": {
            "Q": q,
            "df": 2,
            "p": float(chi2.sf(q, 2)),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    path = ROOT / "clinical.json"
    out = json.dumps(calculate(), indent=2, allow_nan=False) + "\n"
    if parser.parse_args().write:
        path.write_text(out)
    else:
        assert path.read_text() == out
