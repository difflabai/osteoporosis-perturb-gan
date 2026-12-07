"""Score the external fracture forecast and calculate absolute clinical differences."""

import argparse
import json
import sys
from itertools import product
from math import hypot, sqrt
from statistics import NormalDist

import numpy as np
from data import CONDITIONS, ROOT, SAMPLING, SOURCES, counts, record

# Use the same odds correction as the existing clinical event benchmark.
sys.path.insert(0, str(ROOT.parent / "replication_priorities/clinical_events"))
from train_arms import population_probability


def wilson(k, n):
    z = NormalDist().inv_cdf(0.975)
    p = k / n
    denom = 1 + z**2 / n
    center = (p + z**2 / (2 * n)) / denom
    width = z / denom * sqrt(p * (1 - p) / n + z**2 / (4 * n * n))
    return center - width, center + width


def difference(k, n):
    """First arm minus second arm, ordinary independent-group Newcombe interval."""
    p, q = k[0] / n[0], k[1] / n[1]
    pl, pu = wilson(k[0], n[0])
    ql, qu = wilson(k[1], n[1])
    d = float(p - q)
    return {
        "difference": d,
        "ci95": [d - hypot(p - pl, qu - q), d + hypot(pu - p, q - ql)],
    }


def predictions(cohort):
    n, k, digests = counts(cohort)
    out = {
        "source_pooled": np.repeat(k.sum() / n.sum(), 2),
        "source_arm": k / n,
        "jeffreys_arm": (k + 0.5) / (n + 1),
    }
    for variant, sampling in product(("primary", "challenger"), SAMPLING):
        seed_risks = []
        for seed in (22, 251):
            path = ROOT / "fits" / f"{cohort}-{sampling}-{variant}-{seed}.json"
            fit = json.loads(path.read_text())
            if [
                fit[key]
                for key in (
                    "source_cohort",
                    "sampling",
                    "variant",
                    "seed",
                    "conditions",
                    "source_sha256",
                    "event_multiplier",
                    "draws",
                )
            ] != [
                cohort,
                sampling,
                variant,
                seed,
                list(CONDITIONS),
                digests,
                SAMPLING[sampling],
                4096,
            ]:
                raise ValueError(f"Fit identity differs at {path}")
            sample = np.asarray(fit["fracture_draws"])
            if sample.shape != (2,) or np.any((sample < 0) | (sample > 4096)):
                raise ValueError("Invalid draw count")
            seed_risks.append(population_probability(sample / 4096, SAMPLING[sampling]))
        out[f"{variant}_{sampling}"] = np.mean(seed_risks, axis=0)
    return out


def evaluate():
    data = json.loads((ROOT / "sources/clinical.json").read_text())
    study = data["white5"]
    n = np.array(study["assigned"])
    k = np.array(study["recorded_periprosthetic_fracture_at_12mo"])
    death = np.array(study["deaths_at_12mo"])
    observed = difference(k[::-1], n[::-1])
    scores = {}
    for cohort in SOURCES:
        scores[cohort] = {}
        for method, risk in predictions(cohort).items():
            reduction = risk[1] - risk[0]
            scores[cohort][method] = {
                "risk": risk.tolist(),
                "fracture_reduction": reduction,
                "absolute_reduction_error": abs(reduction - observed["difference"]),
                "brier": (k * (1 - risk) ** 2 + (n - k) * risk**2).sum() / n.sum(),
            }
    # The fracture row does not partition the 16 reported cases by timing.
    postop = [-k[0] / n[0], k[1] / n[1]]
    joint = []
    for overlap in product(
        *(
            range(max(0, int(d + f - total)), min(d, f) + 1)
            for d, f, total in zip(death, k, n, strict=True)
        )
    ):
        neither = n - death - k + np.array(overlap)
        joint.append(difference(neither, n))
    registry = {}
    for row in data["talsnes"]["rows"]:
        registry[row["asa"]] = difference(row["died_day_0_or_1"], row["operations"])
    return {
        "observed_fracture_reduction": observed,
        "early_documented_death_differences": {
            month: difference(study[f"deaths_at_{month}"], n)
            for month in ("1mo", "4mo")
        },
        "death_difference_cemented_minus_uncemented": difference(death, n),
        "additional_surgery_difference_cemented_minus_uncemented": difference(
            study["additional_hip_surgery_at_12mo"], n
        ),
        "return_home_difference_cemented_minus_uncemented": difference(
            study["returned_home"], study["admitted_from_home"]
        ),
        "postoperative_only_reduction_possible_from_table3": postop,
        "neither_recorded_event_difference_range": [
            min(j["difference"] for j in joint),
            max(j["difference"] for j in joint),
        ],
        "neither_recorded_event_sampling_sensitivity": [
            min(j["ci95"][0] for j in joint),
            max(j["ci95"][1] for j in joint),
        ],
        "day_0_to_1_crude_mortality_difference_cemented_minus_uncemented": registry,
        "forecasts": scores,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record(ROOT / "results.json", evaluate(), p.parse_args().write)
    print("Verified the held-out trial scores and clinical contrasts")
