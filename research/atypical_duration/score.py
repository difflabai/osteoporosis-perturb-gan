"""Score duration-specific rare-event rates in the geographically separate cohort."""

import argparse
import csv
import hashlib
import io
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, isotonic_regression
from scipy.special import xlogy
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parent
PER = 100_000
MID = np.arange(1, 12, 2)


def rate_ci(k, time):
    lo = 0 if k == 0 else chi2.ppf(0.025, 2 * k) / 2
    hi = chi2.ppf(0.975, 2 * (k + 1)) / 2
    return np.array([lo, hi]) * PER / time


def baselines(k, rates):
    time = PER * k / rates

    # Profile the intercept out of the offset Poisson likelihood.
    def distribution(slope):
        mass = time * np.exp(slope * MID)
        return mass / mass.sum()

    slope = brentq(
        lambda s: distribution(s) @ MID - np.average(MID, weights=k), -2.0, 2.0
    )
    return {
        "raw": rates,
        "monotone": isotonic_regression(rates, weights=time).x,
        "log_linear": k.sum() * distribution(slope) * PER / time,
        "pooled": np.full(len(k), PER * k.sum() / time.sum()),
    }


def losses(q, k, t):
    mean = q * t / PER
    d = 2 * np.sum(xlogy(k, k / mean) - (k - mean))
    late = np.average(q[-2:], weights=t[-2:])
    late_actual = PER * k[-2:].sum() / t[-2:].sum()
    return {
        "deviance": float(d),
        "expected_cases": float(mean.sum()),
        "late_rate": float(late),
        "late_error": float(abs(late_actual - late)),
    }


def learn(source):
    rates = {}
    digest = hashlib.sha256((ROOT / "development.json").read_bytes()).hexdigest()
    time = np.array(source["cases"]) * PER / np.array(source["crude"])
    for enc, variant in itertools.product(
        ["direct", "enriched"], ["primary", "challenger"]
    ):
        votes = []
        for seed in (22, 251):
            with np.load(
                ROOT / "weights" / f"{enc}-{variant}-{seed}.npz", allow_pickle=False
            ) as z:
                factor = float(z["enrichment_factor"])
                assert str(z["source_sha256"]) == digest
                assert np.array_equal(np.rint(time).astype(int), z["reference_mass"])
                assert factor == (
                    time.sum() / sum(source["cases"]) if enc == "enriched" else 1.0
                )
                assert z["draws"].shape == (6, 4096, 1)
                assert np.array_equal(
                    np.rint(np.array(source["cases"]) * factor), z["case_mass"]
                )
                votes.append(
                    np.array(
                        [
                            z["risk_750"] * 4096,
                            z["risk_1500"] * 4096,
                            (z["draws"] > 0).sum(axis=(1, 2)),
                        ]
                    )
                )
        for step, hits in zip([750, 1500, 3000], np.sum(votes, axis=0), strict=True):
            rates[f"{enc}_{variant}_{step}"] = (
                PER * (hits + 0.5) / (8192 - hits + 0.5) / factor
            )
    return rates


def score():
    source = json.loads((ROOT / "development.json").read_text())
    north = json.loads((ROOT / "observations.json").read_text())["north"]
    (events,) = north["compatible_event_counts"]
    k, t = np.array(events), np.array(north["person_years"])
    raw = np.array(source["crude"])
    s = np.array(source["cases"])
    methods = baselines(s, raw) | learn(source)
    primary = "enriched_primary_3000"
    bases = ["raw", "monotone", "log_linear"]
    external = {}
    local = {}
    forecasts = {}
    for name, q in methods.items():
        external[name] = losses(q, k, t)
        expected = (q[:2] * t[:2] / PER).sum()
        factor = k[:2].sum() / expected
        adjusted = q * factor
        anchor_ci = rate_ci(k[:2].sum(), expected * PER)
        local[name] = losses(adjusted[2:], k[2:], t[2:])
        local[name].update(
            {
                "factor": float(factor),
                "late_rate_from_anchor_ci": (
                    anchor_ci * external[name]["late_rate"]
                ).tolist(),
            }
        )
        forecasts[name] = {
            "unadjusted": q.tolist(),
            "early_calibrated": adjusted.tolist(),
        }
    # Refit all empirical comparators over the 64 possible corners of the published half-unit rounding bounds.
    corners = {name: [] for name in bases}
    for shifts in itertools.product((-0.05, 0.05), repeat=6):
        for name, q in baselines(s, raw + shifts).items():
            if name in corners:
                corners[name].append(losses(q, k, t)["deviance"])
    best = min(external[b]["deviance"] for b in bases)
    tail = min(external[b]["late_error"] for b in bases)
    late_k, late_t = k[-2:].sum(), t[-2:].sum()
    out = {
        "observed_late": {
            "cases": int(late_k),
            "person_years": int(late_t),
            "rate": float(PER * late_k / late_t),
            "ci": rate_ci(late_k, late_t).tolist(),
        },
        "source_enrichment": float((s * PER / raw).sum() / s.sum()),
        "forecasts": forecasts,
        "external": external,
        "early_calibrated": local,
        "rounded_deviance_bounds": {b: [min(v), max(v)] for b, v in corners.items()},
        "advances": bool(
            external[primary]["deviance"] <= 0.9 * best
            and external[primary]["late_error"] < tail
        ),
    }
    buf = io.StringIO(newline="")
    wr = csv.writer(buf, lineterminator="\n")
    wr.writerow(
        [
            "exposure_years",
            "northern_person_years",
            "northern_cases",
            "northern_rate",
            "ci_low",
            "ci_high",
            *methods,
        ]
    )
    for i, label in enumerate(source["duration"]):
        wr.writerow(
            [
                label,
                t[i],
                k[i],
                round(PER * k[i] / t[i], 5),
                *np.round(rate_ci(k[i], t[i]), 5),
                *[round(q[i], 5) for q in methods.values()],
            ]
        )
    return out, buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result, rows = score()
    for name, content in [
        ("results.json", json.dumps(result, indent=2, allow_nan=False) + "\n"),
        ("forecasts.csv", rows),
    ]:
        path = ROOT / name
        if args.write:
            path.write_text(content)
        elif path.read_text() != content:
            raise ValueError(f"Score differs from {name}")
    print(
        "Verified both transfer tests, fitted checkpoints, incidence intervals and source-rate rounding bounds"
    )
