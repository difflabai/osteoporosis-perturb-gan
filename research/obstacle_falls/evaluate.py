"""Verify fall-calendar outcomes, forecasts and assessment decisions across arms."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean

from scipy.stats import beta
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from source import ARMS, ROOT, archive, load, training


def fallen(p):
    return p["falls"] is not None and p["falls"] > 0


def unresolved(p):
    return not fallen(p) and p["years"] != 1


def summarize(people):
    observed = [p for p in people if p["falls"] is not None]
    events = sum(fallen(p) for p in observed)
    years = round(sum(p["years"] for p in observed), 2)
    count = sum(p["falls"] for p in observed)
    return {
        "total": len(people),
        "monitored": len(observed),
        "fallers": events,
        "falls": count,
        "person_years": years,
        "falls_per_person_year": count / years if years else None,
        "unknown_annual": sum(unresolved(p) for p in people),
        "annual_risk_bounds": [
            events / len(people),
            (events + sum(unresolved(p) for p in people)) / len(people),
        ]
        if people
        else None,
    }


def clinical(people):
    strata = {}
    for label, cohort in (
        ("all", people),
        ("level_independent", [p for p in people if p["independent"]]),
        ("needs_walking_help", [p for p in people if p["independent"] is False]),
        ("full_year", [p for p in people if p["years"] == 1]),
    ):
        strata[label] = {}
        for key, subset in (
            ("perfect", [p for p in cohort if p["clearance"] == 100]),
            (
                "missed",
                [
                    p
                    for p in cohort
                    if p["clearance"] is not None and p["clearance"] < 100
                ],
            ),
            ("unmeasured", [p for p in cohort if p["clearance"] is None]),
        ):
            strata[label][key] = summarize(subset)
    return strata


def fit_probabilities(held, data):
    specfile = ROOT.parent / "replication_priorities/inputs/formulation.json"
    spec = json.loads(specfile.read_text())
    digest = hashlib.sha256(specfile.read_bytes()).hexdigest()
    path = ROOT / "training" / f"{held}.json"
    archive(path, data, False)
    source_digest = hashlib.sha256(path.read_bytes()).hexdigest()
    sizes = [sum(n for _, n in h) for h in data["fall_counts_missed_then_perfect"]]
    forecasts = {}
    for variant in spec["variants"]:
        counts = []
        for seed in spec["seeds"]:
            record = json.loads(
                (ROOT / "fits" / f"{held}-{variant}-{seed}.json").read_text()
            )
            expected = {
                "held_arm": held,
                "release": spec["release"],
                "formulation_sha256": digest,
                "training_sha256": source_digest,
                "draws_per_status": 4096,
                "seed": seed,
                "training_people": sizes,
                "variant": variant,
            }
            hits = record.pop("fall_draws")
            if (
                record != expected
                or len(hits) != 2
                or any(type(n) is not int or not 0 <= n <= 4096 for n in hits)
            ):
                raise ValueError(
                    "Forecast differs from its registered input or settings"
                )
            counts.append(hits)
        forecasts[variant] = [mean(v) / 4096 for v in zip(*counts, strict=True)]
    return forecasts


def predictions(people, held):
    train = [
        p
        for p in people
        if p["arm"] != held and p["clearance"] is not None and p["falls"] is not None
    ]
    test = [p for p in people if p["arm"] == held]

    def rate(rows):
        return (sum(fallen(p) for p in rows) + 0.5) / (len(rows) + 1)

    marg = rate(train)
    rates = [
        rate([p for p in train if (p["clearance"] == 100) == g]) for g in (False, True)
    ]
    model = make_pipeline(
        StandardScaler(), LogisticRegression(C=1, tol=1e-10, max_iter=1000)
    )
    model.fit([[p["clearance"]] for p in train], [fallen(p) for p in train])
    gan = fit_probabilities(held, training(people, held))
    out = []
    for p in test:
        c = p["clearance"]
        if c is None:
            out.append((p, {}))
            continue
        idx = int(c == 100)
        probs = {
            "pooled": marg,
            "matched": rates[idx],
            "logistic": float(model.predict_proba([[c]])[0, 1]),
        }
        probs.update({k: v[idx] for k, v in gan.items()})
        out.append((p, probs))
    return out


def decision(people, skipped):
    possible = sum(fallen(p) or unresolved(p) for p in skipped)
    n = len(skipped)
    upper = (
        (1.0 if possible == n else float(beta.ppf(0.95, possible + 1, n - possible)))
        if n
        else None
    )
    return {
        "assess": len(people) - n,
        "skip": n,
        "recorded_fallers_missed": sum(fallen(p) for p in skipped),
        "unresolved_skipped": sum(unresolved(p) for p in skipped),
        "annual_risk_upper_95": upper,
    }


def score(rows, method):
    measured = [(p, q[method]) for p, q in rows if q and p["falls"] is not None]
    skipped = [p for p, q in rows if q and q[method] < 0.30]
    return dict(
        scored=len(measured),
        brier=mean((q - int(fallen(p))) ** 2 for p, q in measured),
        **decision([p for p, _ in rows], skipped),
    )


def evaluate(people):
    held = {arm: predictions(people, arm) for arm in ARMS.values()}
    rows = [row for fold in held.values() for row in fold]
    methods = ("pooled", "matched", "logistic", "primary", "challenger")
    pooled = {m: score(rows, m) for m in methods}
    upper = pooled["primary"]["annual_risk_upper_95"]
    return {
        "clinical": clinical(people),
        "pooled": pooled,
        "by_arm": {a: {m: score(x, m) for m in methods} for a, x in held.items()},
        "direct": {
            "assess_everyone": decision(people, []),
            "skip_perfect": decision(
                people, [p for p in people if p["clearance"] == 100]
            ),
        },
        # Archive every distinct assigned probability without publishing identifiers.
        "forecasts": {
            arm: [
                {"clearance": c, "probabilities": q}
                for c, q in sorted({p["clearance"]: q for p, q in group if q}.items())
            ]
            for arm, group in held.items()
        },
        "advance_primary": all(
            pooled["primary"]["brier"] < pooled[m]["brier"] for m in methods[:3]
        )
        and upper is not None
        and upper < 0.10,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    archive(ROOT / "results.json", evaluate(load(args.workbook)), args.write)
