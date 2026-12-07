"""Verify clinical recovery counts and the held-arm walking prognosis."""

import argparse
import hashlib
import json
import sys
from statistics import mean

from source import ARMS, ROOT, counts, store

sys.path.insert(0, str(ROOT.parent / "replication_priorities"))
from external_populations.evaluate import effect

VISITS = {
    "end_of_training": (1,),
    "four_weeks": (2,),
    "twelve_months": (3,),
    "both_early_visits": (1, 2),
    "all_surfaces_four_weeks": (2,),
}


def recovery(patterns):
    estimates = {}
    for label, visits in VISITS.items():
        threshold = 5 if label == "all_surfaces_four_weeks" else 4
        cells = {}
        for arm in ARMS.values():
            eligible = successes = unknown = 0
            for group, *scores, n in patterns:
                if group != arm or scores[0] is None or scores[0] >= 4:
                    continue
                eligible += n
                values = [scores[i] for i in visits]
                if any(v is not None and v < threshold for v in values):
                    continue
                if None in values:
                    unknown += n
                else:
                    successes += n
            cells[arm] = {
                "eligible": eligible,
                "recovered": successes,
                "unknown": unknown,
            }
        c = cells["usual"]
        for arm in ("adaptability", "conventional"):
            a = cells[arm]
            e, n = a["recovered"], a["eligible"]
            f, m = c["recovered"], c["eligible"]
            diff = e / n - f / m
            a["difference_vs_usual"] = diff
            a["newcombe_95ci"] = list(effect(e, n, f, m))
            a["missing_status_bounds"] = [
                diff - c["unknown"] / m,
                diff + a["unknown"] / n,
            ]
        estimates[label] = cells
    return estimates


def forecasts(held, source, spec, digest):
    hist = json.loads(source.read_text())
    totals = [sum(h) for h in hist]
    events = [sum(h[:4]) for h in hist]
    pooled = (sum(events) + 0.5) / (sum(totals) + 1)
    result = {
        "pooled": [pooled, pooled],
        "matched": [(y + 0.5) / (n + 1) for y, n in zip(events, totals, strict=True)],
        "carry_status": [0.0, 1.0],
    }
    for variant in spec["variants"]:
        members = []
        for seed in spec["seeds"]:
            record = json.loads(
                (ROOT / "fits" / f"{held}-{variant}-{seed}.json").read_text()
            )
            if (record["held_arm"], record["variant"], record["seed"]) != (
                held,
                variant,
                seed,
            ) or (
                record["formulation_sha256"] != digest
                or record["release"] != spec["release"]
                or record["training_sha256"]
                != hashlib.sha256(source.read_bytes()).hexdigest()
                or record["training_people"] != totals
                or record["draws_per_status"] != 4096
            ):
                raise ValueError(
                    "Fit does not match its source and registered settings"
                )
            hits = record["dependency_draws"]
            if len(hits) != 2 or any(
                type(x) is not int or not 0 <= x <= 4096 for x in hits
            ):
                raise ValueError("Invalid generated dependency count")
            members.append([x / 4096 for x in hits])
        result[variant] = list(map(mean, zip(*members, strict=True)))
    return result


def score(cells):
    total = sum(n for _, _, n in cells)
    return {
        "paired_people": total,
        "still_dependent": sum(y * n for _, y, n in cells),
        "brier": sum((p - y) ** 2 * n for p, y, n in cells) / total,
        "flagged": sum(n for p, _, n in cells if p >= 0.30),
        "detected": sum(y * n for p, y, n in cells if p >= 0.30),
    }


def evaluate():
    spec_bytes = (
        ROOT.parent / "replication_priorities/inputs/formulation.json"
    ).read_bytes()
    digest = hashlib.sha256(spec_bytes).hexdigest()
    spec = json.loads(spec_bytes)
    obs = json.loads((ROOT / "observed.json").read_text())
    patterns = obs["patterns"]
    pool, by_arm, probabilities = {}, {}, {}
    for arm in ARMS.values():
        src = ROOT / "training" / f"{arm}.json"
        if json.loads(src.read_text()) != counts(patterns, arm):
            raise ValueError(f"Training inputs differ for held-out {arm}")
        probabilities[arm] = forecasts(arm, src, spec, digest)
        by_arm[arm] = {}
        for method, p in probabilities[arm].items():
            scores = [
                (p[int(t1 < 4)], int(t2 < 4), n)
                for group, _, t1, t2, _, n in patterns
                if group == arm and t1 is not None and t2 is not None
            ]
            pool.setdefault(method, []).extend(scores)
            by_arm[arm][method] = score(scores)
    pooled = {method: score(cells) for method, cells in pool.items()}
    primary_wins = sum(
        scores["primary"]["brier"] < scores["matched"]["brier"]
        for scores in by_arm.values()
    )
    advances = primary_wins >= 2 and all(
        pooled["primary"]["brier"] < pooled[m]["brier"]
        for m in ("pooled", "matched", "carry_status")
    )
    return {
        "clinical_recovery": recovery(patterns),
        "calendar_falls": obs["falls"],
        "predicted_dependency_by_t1_status": probabilities,
        "scores_by_held_arm": by_arm,
        "pooled_scores": pooled,
        "primary_arm_wins_against_matched": primary_wins,
        "advance_model": advances,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    store(ROOT / "results.json", evaluate(), parser.parse_args().write)
