"""Compare frozen forecasts with Saag randomized fracture and safety outcomes."""

import argparse
import json
from math import hypot, sqrt
from pathlib import Path

import pandas as pd
import requests

from source import HERE, SITES, save

# Saag et al. NEJM 2007, Table 2 and Fractures section. Each row counts
# people with events / people assessed on teriparatide and alendronate.
PRIMARY_COUNTS = {
    "vertebral": (1, 171, 10, 165),
    "vertebral_subset": (1, 171, 6, 165),
    "clinical_vertebral": (0, 171, 3, 165),
    "nonvertebral": (12, 214, 8, 214),
    "nonvertebral_subset": (5, 214, 3, 214),
}
SAFETY_COUNTS = {
    "predose_ca_gt_10.5": (38, 211, 12, 209),
    "repeated_predose_ca_gt_10.5": (10, 195, 4, 196),
    "predose_ca_ge_11": (8, 211, 2, 209),
    "serious_adverse_event": (45, 214, 39, 214),
    "nausea": (30, 214, 15, 214),
    "injection_related_event": (24, 214, 14, 214),
    "discontinued": (64, 214, 70, 214),
}
# Registry names, selected by treatment title. Paired-film denominators
# come from the 36-month publication, doi:10.1002/art.24879.
FOLLOWUP = {
    "vertebral": (["Vertebral Fracture"], 173, 169),
    "vertebral_subset": (
        [
            "Severity-Radiographic Vertebral Fracture: Moderate",
            "Severity-Radiographic Vertebral Fracture: Severe",
        ],
        173,
        169,
    ),
    "nonvertebral": (["Nonvertebral Fracture"], 214, 214),
    "nonvertebral_subset": (["Nonvertebral Fragility Fracture"], 214, 214),
    "any_fracture": (["Any Fracture"], 214, 214),
}


def followup(cache):
    cache.mkdir(exist_ok=True, parents=True)
    file = cache / "NCT00051558.json"
    if not file.exists():
        response = requests.get(
            "https://clinicaltrials.gov/api/v2/studies/NCT00051558", timeout=35
        )
        response.raise_for_status()
        file.write_bytes(response.content)
    trial = json.loads(file.read_bytes())
    assert trial["protocolSection"]["identificationModule"]["nctId"] == "NCT00051558"
    measures = trial["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]
    (measure,) = [m for m in measures if m["title"].startswith("Any Fracture,")]
    groups = {g["title"]: g["id"] for g in measure["groups"]}
    assert "36" in measure["timeFrame"]
    counts = {
        c["title"]: {
            x["groupId"]: int(x["value"]) for x in c["categories"][0]["measurements"]
        }
        for c in measure["classes"]
    }
    return {
        ep: (
            sum(counts[k][groups["Teriparatide"]] for k in keys),
            tn,
            sum(counts[k][groups["Alendronate"]] for k in keys),
            cn,
        )
        for ep, (keys, tn, cn) in FOLLOWUP.items()
    }


def wilson(y, n):
    z, p = 1.959963984540054, y / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    radius = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return center - radius, center + radius


def effects(counts, months):
    rows = []
    for endpoint, (ty, tn, cy, cn) in counts.items():
        t, c = ty / tn, cy / cn
        tl, th = wilson(ty, tn)
        cl, ch = wilson(cy, cn)
        delta = c - t
        rows.append(
            {
                "endpoint": endpoint,
                "months": months,
                "teriparatide_events": ty,
                "teriparatide_assessed": tn,
                "alendronate_events": cy,
                "alendronate_assessed": cn,
                "teriparatide_observed": t,
                "alendronate_observed": c,
                "fewer_per100": 100 * delta,
                "lower": 100 * (delta - hypot(c - cl, th - t)),
                "upper": 100 * (delta + hypot(ch - c, t - tl)),
            }
        )
    return pd.DataFrame(rows)


def evaluate(cache, write):
    outcomes = pd.concat([effects(PRIMARY_COUNTS, 18), effects(followup(cache), 36)])
    save(outcomes, "fractures.csv", write)
    harms = effects(SAFETY_COUNTS, 18)
    harms["excess_per100"] = -harms.pop("fewer_per100")
    harms[["lower", "upper"]] = -harms[["upper", "lower"]].to_numpy()
    save(harms, "safety.csv", write)
    forecasts = pd.read_csv(HERE / "forecast_risks.csv", float_precision="round_trip")
    comparisons = []
    for months in [18, 36]:
        for horizon in [months, 24]:
            target = outcomes[outcomes.months == months].drop(columns="months")
            pred = forecasts[forecasts.months == horizon].rename(
                columns={"months": "forecast_months"}
            )
            joined = pred.merge(target, on="endpoint", validate="many_to_one")
            joined["target_months"] = months
            joined["abs_benefit_error"] = (
                joined.benefit_per100 - joined.fewer_per100
            ).abs()
            joined["mean_arm_error"] = 50 * (
                (joined.teriparatide_risk - joined.teriparatide_observed).abs()
                + (joined.oral_bp_risk - joined.alendronate_observed).abs()
            )
            comparisons.append(joined)
    scores = pd.concat(comparisons, ignore_index=True)
    save(scores, "forecast_errors.csv", write)
    primary = scores[
        (scores.forecast_months == 18)
        & (scores.target_months == 18)
        & scores.endpoint.isin(SITES)
    ]
    gates = primary.pivot(
        index="method", columns="endpoint", values="abs_benefit_error"
    )
    gates.columns = [f"{site}_benefit_error" for site in gates]
    gates["mean_arm_error"] = primary.groupby("method").mean_arm_error.mean()
    save(gates.reset_index(), "decision.csv", write)
    ty, tn, cy, cn = PRIMARY_COUNTS["vertebral"]
    treated = 214
    missing_t, missing_c = treated - tn, treated - cn
    missing = {
        "teriparatide_missing": missing_t,
        "alendronate_missing": missing_c,
        "documented_difference_per100": 100 * (cy - ty) / treated,
        "minimum_possible_per100": 100 * (cy - ty - missing_t) / treated,
        "maximum_possible_per100": 100 * (cy + missing_c - ty) / treated,
        "additional_teriparatide_cases_to_tie_if_no_missing_alendronate_cases": cy - ty,
    }
    save(pd.DataFrame([missing]), "missing_films.csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    evaluate(args.cache, args.write)
