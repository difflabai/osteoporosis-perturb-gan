"""Compare locked treatment rules and summarize directly observed recovery."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import ARMS, HERE, baseline, extract, get_rows, table
from scipy.stats import t

CATEGORIES = ("community", "household", "wheelchair", "bedridden")
VISITS = {
    2: ("BS", "BX BY BZ CA", "CG", "CH", "CE", "CF"),
    4: ("CK", "CP CQ CR CS", "CY", "CZ", "CW", "CX"),
    6: ("DC", "DH DI DJ DK", "DQ", "DR", "DO", "DP"),
    12: ("DU", "DZ EA EB EC", "EI", "EJ", "EG", "EH"),
    24: ("FM", "FR FS FT FU", "GA", "GB", "FY", "FZ"),
}


def read_visits(cache):
    rows = get_rows(cache)
    people = baseline(rows)
    visits = []
    for week, (hhs, cats, tug, tug_miss, chair, chair_miss) in VISITS.items():
        cols = {
            "hhs": hhs,
            "tug": tug,
            "tug_not_done": tug_miss,
            "chair": chair,
            "chair_not_done": chair_miss,
            "death": "HC",
        }
        cols.update(zip(CATEGORIES, cats.split()))
        d = extract(rows, people, cols).copy()
        flags = d[list(CATEGORIES)].apply(pd.to_numeric, errors="raise")
        assert flags.isin([0, 1]).where(flags.notna(), True).all().all()
        known = flags.eq(1).sum(axis=1)
        assert (known <= 1).all()
        d["ambulation"] = flags.fillna(0).idxmax(axis=1).where(known == 1, "unrecorded")
        for test in ("tug", "chair"):
            times = pd.to_numeric(d[test], errors="raise")
            marked = pd.to_numeric(d[test + "_not_done"], errors="raise").eq(1)
            if (marked & times.gt(0)).any():
                raise ValueError(f"{test}: a positive time is also marked not done")
            d[test] = times.where(times.gt(0) & ~marked)
        d["hhs"] = pd.to_numeric(d.hhs, errors="raise")
        assert d.hhs.dropna().between(0, 100).all()
        d["death"] = pd.to_numeric(d.death, errors="raise").eq(1)
        visits.append(d.assign(week=week).reset_index())
    return pd.concat(visits, ignore_index=True)


def welch(active, control):
    a, b = active.dropna().to_numpy(), control.dropna().to_numpy()
    v = np.array([a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)])
    df = v.sum() ** 2 / np.sum(v**2 / (np.array([len(a), len(b)]) - 1))
    delta = a.mean() - b.mean()
    span = t.ppf(0.975, df) * np.sqrt(v.sum())
    return {
        "n_active": len(a),
        "n_control": len(b),
        "active_mean": a.mean(),
        "control_mean": b.mean(),
        "difference": delta,
        "lower95": delta - span,
        "upper95": delta + span,
    }


def summarize(visits, write):
    comparisons, counts = [], []
    for week, d in visits.groupby("week"):
        active, control = [d[d.arm == arm] for arm in ARMS[::-1]]
        for test in ["hhs", "tug", "chair"]:
            if min(active[test].count(), control[test].count()) >= 2:
                comparisons.append(
                    dict(week=week, measure=test, **welch(active[test], control[test]))
                )
        for arm, group in d.groupby("arm"):
            row = {
                c: int((group.ambulation == c).sum())
                for c in (*CATEGORIES, "unrecorded")
            }
            counts.append(
                dict(
                    arm=arm,
                    week=week,
                    randomized=len(group),
                    hhs_observed=group.hhs.count(),
                    tug_completed=group.tug.count(),
                    chair_completed=group.chair.count(),
                    **row,
                )
            )
    table("randomized_outcomes.csv", comparisons, write)
    table("mobility_counts.csv", counts, write)


def evaluate(visits, write):
    h = visits.query("week == 12 and held").set_index("subject").sort_index()
    f = pd.read_csv(HERE / "forecasts.csv")
    assert h.hhs.notna().all() and len(h) == 20
    y, active = h.hhs.to_numpy(float), h.arm.eq("teriparatide").to_numpy()
    rng = np.random.default_rng(12025)
    samples = np.column_stack(
        [
            rng.choice(ids, (20000, len(ids)))
            for ids in [np.flatnonzero(~active), np.flatnonzero(active)]
        ]
    )
    metrics, policies = [], []
    rules = {}
    for method, frame in f.groupby("method"):
        v = frame.set_index("subject").loc[h.index]
        factual = np.where(active, v.teriparatide, v.placebo)
        err = np.abs(factual - y)
        metrics.append(
            {
                "method": method,
                "n": len(h),
                "mae": err.mean(),
                "placebo_mae": err[~active].mean(),
                "active_mae": err[active].mean(),
            }
        )
        rules[method] = v.gain.to_numpy()
    rules["no_offers"] = np.full(len(h), -np.inf)
    rules["offer_all"] = np.full(len(h), np.inf)
    for method, gain in rules.items():
        for threshold in (0, 5, 8, 10):
            offer = gain > 0 if threshold == 0 else gain >= threshold
            # Difference of Horvitz–Thompson policy values with p=1/2.
            # The always-placebo reference cancels contributions for nonoffers.
            contributions = 2 * offer * np.where(active, y, -y)
            match = offer == active
            lo, hi = np.quantile(contributions[samples].mean(axis=1), [0.025, 0.975])
            policies.append(
                {
                    "method": method,
                    "threshold": threshold,
                    "offers": offer.sum(),
                    "concordant": match.sum(),
                    "offered_active": (offer & active).sum(),
                    "offered_control": (offer & ~active).sum(),
                    "gain_vs_no_offers": contributions.mean(),
                    "lower95": lo,
                    "upper95": hi,
                }
            )
    table("held_errors.csv", metrics, write)
    table("policy_values.csv", policies, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    data = read_visits(a.cache)
    summarize(data, a.write)
    evaluate(data, a.write)
    keep = ["subject", "arm", "held", "week", "hhs", "ambulation", "tug", "chair"]
    table("visits.csv", data[keep], a.write)
