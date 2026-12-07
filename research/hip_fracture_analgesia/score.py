"""Evaluate the randomized outcomes, forecasts and treatment choices."""

import argparse
import json
import math
from statistics import NormalDist

import numpy as np
from source import ROOT, record
from study import ARMS, participants


def wilson(k, n):
    z = NormalDist().inv_cdf(0.975)
    p = k / n
    divisor = 1 + z * z / n
    center = (p + z * z / (2 * n)) / divisor
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / divisor
    return center - half, center + half


def compare(counts, denominators):
    c, g = [k / n for k, n in zip(counts, denominators, strict=True)]
    (cl, cu), (gl, gu) = [
        wilson(k, n) for k, n in zip(counts, denominators, strict=True)
    ]
    d = g - c
    return {
        "counts": counts,
        "n": denominators,
        "difference": d,
        "ci95": [d - math.hypot(g - gl, cu - c), d + math.hypot(gu - g, c - cl)],
    }


def summarize():
    people = participants()
    arms = [[p for p in people if p["arm"] == arm] for arm in ARMS]
    n = list(map(len, arms))
    effects = {}
    criteria = {
        "mild_pain": lambda p: p["movement_pain"][2] <= 3,
        "normal_extension": lambda p: p["motor_grade"] == 0,
        "improved_2_and_normal": lambda p: (
            p["movement_pain"][0] - p["movement_pain"][2] >= 2 and p["motor_grade"] == 0
        ),
    }
    for cut in [2, 3, 4]:
        criteria[f"pain_le_{cut}_and_normal"] = lambda p, cut=cut: (
            p["movement_pain"][2] <= cut and p["motor_grade"] == 0
        )
    # Exploratory persistence of the early joint response. The public workbook reports strength only at six hours.
    for index, hour in [(3, 24), (4, 48), (5, 72)]:
        criteria[f"early_normal_and_mild_through_{hour}h"] = lambda p, index=index: (
            p["motor_grade"] == 0 and max(p["movement_pain"][2 : index + 1]) <= 3
        )
    for name, criterion in criteria.items():
        effects[name] = compare([sum(criterion(p) for p in arm) for arm in arms], n)
    # Descriptive baseline split for interpreting policy choices in this cohort.
    for severe, label in [(False, "below_8"), (True, "at_least_8")]:
        subgroup = [
            [p for p in rows if (p["movement_pain"][0] >= 8) == severe] for rows in arms
        ]
        effects["joint_baseline_" + label] = compare(
            [
                sum(criteria["pain_le_3_and_normal"](p) for p in rows)
                for rows in subgroup
            ],
            list(map(len, subgroup)),
        )
    age_eligible = [[p for p in rows if p["age_in_reported_range"]] for rows in arms]
    effects["joint_age_65_to_85_sensitivity"] = compare(
        [
            sum(criteria["pain_le_3_and_normal"](p) for p in rows)
            for rows in age_eligible
        ],
        list(map(len, age_eligible)),
    )
    summaries = {}
    for name, arm in zip(ARMS, arms, strict=True):
        summaries[name] = {
            "movement_pain_medians": np.median(
                [p["movement_pain"] for p in arm], axis=0
            ).tolist(),
            "median_fentanyl_ug": [
                float(np.median([p[field] for p in arm]))
                for field in ["fentanyl_0_24_ug", "fentanyl_24_48_ug"]
            ],
            "motor_grades": [sum(p["motor_grade"] == g for p in arm) for g in range(3)],
        }
    forecast = json.loads((ROOT / "predictions.json").read_text())
    assert [(p["row"], p["arm"], p["fold"]) for p in people] == [
        (x["row"], x["arm"], x["fold"]) for x in forecast
    ]
    scores = {}
    y = np.array([criteria["pain_le_3_and_normal"](p) for p in people])
    actual_arm = np.array([p["arm"] == "PENG" for p in people])
    for method in forecast[0]["predictions"]["PENG"]:
        pairs = np.array(
            [[x["predictions"][a][method] for a in ARMS] for x in forecast]
        )
        if not np.isfinite(pairs).all() or np.any((pairs < 0) | (pairs > 1)):
            raise ValueError("Invalid forecast")
        chosen = (pairs[:, 1] - pairs[:, 0]) >= 0.1
        residual = pairs[np.arange(len(y)), actual_arm.astype(int)] - y
        scores[method] = {
            "brier": np.mean(residual**2),
            "offers_peng": int(chosen.sum()),
            "ipw_value": 2 * np.mean(y & (actual_arm == chosen)),
            "brier_by_fold": [
                np.mean(residual[[p["fold"] == f for p in people]] ** 2)
                for f in range(5)
            ],
        }
    uniform = {
        name: 2 * np.mean(y & (actual_arm == (i == 1))) for i, name in enumerate(ARMS)
    }
    primary = scores["primary_mapped"]
    passed = primary["brier"] < min(
        scores[k]["brier"] for k in ["arm_rate", "local_joint", "local_independence"]
    ) and primary["ipw_value"] > max(uniform.values())
    return {
        "arms": list(ARMS),
        "contrasts": effects,
        "summaries": summaries,
        "models": scores,
        "uniform_ipw": uniform,
        "advance_selection": bool(passed),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record("results.json", summarize(), p.parse_args().write)
