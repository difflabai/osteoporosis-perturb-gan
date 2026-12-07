"""Explore local slope calibration and the English chart-review decision after scoring."""

import argparse
import json
from math import ceil, exp, floor, log, sqrt

import numpy as np
from scipy.optimize import brentq
from scipy.stats import hypergeom
from score import MID, PER, ROOT, losses, rate_ci


def duration_slope(cases, time, mid, source=0.0, precision=0.0):
    def score(slope):
        weights = time * np.exp(slope * mid)
        expected = sum(cases) * weights / sum(weights)
        return (cases - expected) @ mid - precision * (slope - source)

    return brentq(score, -3, 3)


def late_forecasts(k, time, south):
    cases = np.array(south["cases"])
    source_time = cases * PER / np.array(south["crude"])
    estimates = []
    for last in (10, 11, 12):
        mid = MID.copy()
        mid[-1] = last
        reference = duration_slope(cases, source_time, mid)
        for n in (2, 3, 4):
            local = slice(0, n)
            fitted = duration_slope(k[local], time[local], mid[local])
            shrunk = duration_slope(
                k[local], time[local], mid[local], reference, (5 / log(2)) ** 2
            )
            for method, b in {
                "pooled": 0.0,
                "source_slope": reference,
                "local_slope": fitted,
                "shrunk_slope": shrunk,
            }.items():
                trend = np.exp(b * mid)
                rates = PER * sum(k[local]) * trend / (time[local] @ trend[local])
                score = losses(rates[-2:], k[-2:], time[-2:])
                estimates.append(
                    {
                        "upper_midpoint": last,
                        "local_years_under": 2 * n,
                        "method": method,
                        "annual_log_slope": b,
                        "late_cells": rates[-2:].tolist(),
                        "late_rate": score["late_rate"],
                        "expected_events": score["expected_cases"],
                        "deviance": score["deviance"],
                    }
                )
    rr = []
    for events, exposure in ((cases, source_time), (k, time)):
        early, late = (slice(0, 2), slice(-2, None))
        rr.append(
            (events[late].sum() / exposure[late].sum())
            / (events[early].sum() / exposure[early].sum())
        )
    ratio = rr[1] / rr[0]
    se = sqrt(
        sum(1 / n for n in (sum(cases[:2]), sum(cases[-2:]), sum(k[:2]), sum(k[-2:])))
    )
    return {
        "forecasts": estimates,
        "regional_late_vs_early_rate_ratios": rr,
        "north_over_south_rate_ratio_ratio": ratio,
        "approximate_interval": [ratio * exp(-1.96 * se), ratio * exp(1.96 * se)],
    }


def review_interval(total, sample, confirmed):
    possible = np.arange(total + 1)
    kept = possible[
        (hypergeom.sf(confirmed - 1, total, possible, sample) >= 0.025)
        & (hypergeom.cdf(confirmed, total, possible, sample) >= 0.025)
    ]
    return [int(kept.min()), int(kept.max())]


def compatible_counts(low, high, py, total):
    return [max(0, ceil(py * low / PER)), min(total, floor(py * high / PER))]


def review_options(k, time, england):
    rows = []
    for start, total, py in zip(
        (1, 2), england["counts"], england["person_years"], strict=True
    ):
        bands = [start, start + 1]
        rates = PER * k[bands] / time[bands]
        intervals = [rate_ci(k[i], time[i]) for i in bands]

        low, high = compatible_counts(min(rates), max(rates), py, total)
        reviews = [review_interval(total, 20, x) for x in range(21)]
        above = [x for x, (lower, _) in enumerate(reviews) if lower > high]
        below = [x for x, (_, u) in enumerate(reviews) if u < low]
        rows.append(
            {
                "prior_years": 2 * start + 1,
                "candidate_cases": total,
                "person_years": py,
                "coded_rate": PER * total / py,
                "northern_adjacent_rates": rates.tolist(),
                "compatible_confirmed": [low, high],
                "limits_using_marginal_northern_intervals": compatible_counts(
                    min(a for a, b in intervals),
                    max(b for a, b in intervals),
                    py,
                    total,
                ),
                "review_n": 20,
                "uppermost_confirmations_below_range": max(below, default=None),
                "fewest_confirmations_above_range": min(above, default=None),
                "confirmed_total_intervals_from_0_to_20": reviews,
            }
        )
    return rows


def calculate():
    obs = json.loads((ROOT / "observations.json").read_text())
    south = json.loads((ROOT / "development.json").read_text())
    k = np.array(obs["north"]["compatible_event_counts"][0])
    time = np.array(obs["north"]["person_years"])
    return {
        "local_duration": late_forecasts(k, time, south),
        "chart_review": review_options(k, time, obs["england"]),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    result = json.dumps(calculate(), indent=2, allow_nan=False) + "\n"
    path = ROOT / "sensitivity.json"
    if p.parse_args().write:
        path.write_text(result)
    elif path.read_text() != result:
        raise ValueError("Local duration or chart review sensitivities differ")
    print("Verified exploratory forecasts and finite-population chart review intervals")
