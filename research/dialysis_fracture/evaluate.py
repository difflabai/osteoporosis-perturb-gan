"""Evaluate fixed forecasts and study-period-aligned risks with death competing."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from data import HERE, PROP, landmark, records, save
from predict import propensity

BOOT = 4000
HORIZON = 36


def cumulative(time, cause, weights):
    """Each row of weights represents one patient bootstrap sample or the point estimate."""
    times = np.unique(time[(cause != 0) & (time <= HORIZON)])
    survival = np.ones(len(weights))
    risk = np.zeros(len(weights))
    for day in times:
        at_risk = weights[:, time >= day].sum(1)
        event = weights[:, time == day]
        codes = cause[time == day]
        frac = np.divide(
            survival, at_risk, out=np.zeros_like(survival), where=at_risk > 0
        )
        risk += frac * event[:, codes == 1].sum(1)
        survival -= frac * event[:, codes != 0].sum(1)
    return risk


def arm_estimates(g, outcome, weighted, crossover, rng):
    time = (g.time if outcome == "fracture" else g.end - g.month).to_numpy(float)
    code = (g.event if outcome == "fracture" else g.death_flag).to_numpy(int)
    if crossover:
        switch = np.where(g.treated.eq(0), g.start - g.month, np.inf)
        code = np.where(switch < time, 0, code)
        time = np.minimum(time, switch)
    weight = g.weight.to_numpy() if weighted else np.ones(len(g))
    counts = rng.multinomial(len(g), np.full(len(g), 1 / len(g)), size=BOOT)
    risk = cumulative(time, code, np.vstack([weight, counts * weight]))
    e = (time <= HORIZON) & (code == 1)
    cens = (time < HORIZON) & (code == 0)
    info = {
        "n": len(g),
        "ess": weight.sum() ** 2 / (weight @ weight),
        "events": e.sum(),
        "competing": int(((time <= HORIZON) & (code == 2)).sum()),
        "early_censor": cens.sum(),
        "risk": risk[0],
        "low_bound": (weight @ e) / weight.sum(),
        "high_bound": (weight @ (e | cens)) / weight.sum(),
    }
    return info, risk


def comparison(g, label, outcome, weighted, crossover=False):
    arms = {}
    risks = {}
    rng = np.random.default_rng(20261208)
    for arm, s in g.groupby("treated"):
        arms[arm], risks[arm] = arm_estimates(s, outcome, weighted, crossover, rng)
    row = {
        "landmark_month": g.month.iloc[0],
        "cohort": label,
        "outcome": outcome,
        "weights": "overlap" if weighted else "none",
        "censor_later_start": int(crossover),
    }
    for arm, info in arms.items():
        row.update({f"{k}{arm}": v for k, v in info.items()})
    if len(risks) == 2:
        diff = risks[0] - risks[1]
        row.update(
            {
                "deferred_minus_started": diff[0],
                "lo": np.quantile(diff[1:], 0.025),
                "hi": np.quantile(diff[1:], 0.975),
            }
        )
    return row


def balance(g):
    rows = []
    for name in PROP:
        values = g[name].fillna(g[name].median())
        both = [values[g.treated.eq(a)].std(ddof=0) for a in [0, 1]]
        scale = np.sqrt(np.mean(np.square(both)))
        for weighted in [False, True]:
            means = []
            for arm in [0, 1]:
                sub = g.treated.eq(arm)
                means.append(
                    np.average(
                        values[sub], weights=g.loc[sub, "weight"] if weighted else None
                    )
                )
            rows.append(
                {
                    "month": g.month.iloc[0],
                    "variable": name,
                    "weighted": int(weighted),
                    "deferred_mean": means[0],
                    "started_mean": means[1],
                    "smd": (means[1] - means[0]) / scale,
                }
            )
    return rows


def evaluate(cache, write):
    d = records(cache, "all")
    forecast = pd.read_csv(HERE / "forecasts.csv")
    held_ids = set(d.loc[~d.dev, "person"])
    for _, s in forecast.groupby("method"):
        assert s.person.is_unique and set(s.person) == held_ids
    primary = forecast.loc[
        forecast.method.eq("primary_3000"), ["person", "flag", "p_exposed"]
    ]
    rows, errors, balances, coverage = [], [], [], []
    for month in [0, 6, 12]:
        g = landmark(d, month)
        g["month"] = month
        for dev in [True, False]:
            target = g.dev.eq(dev)
            g.loc[target, "propensity"] = propensity(g.loc[~target], g.loc[target])
        g["weight"] = np.where(g.treated.eq(1), 1 - g.propensity, g.propensity)
        balances.extend(balance(g))
        for arm, s in g.groupby("treated"):
            coverage.append(
                {
                    "month": month,
                    "arm": arm,
                    "n": len(s),
                    "known_fracture_status": s.known.sum(),
                    "later_start_anytime": int(
                        (s.start.gt(month) & np.isfinite(s.start)).sum()
                    ),
                    "later_start_within_36m": int(
                        s.start.between(month, month + 36, inclusive="right").sum()
                    ),
                    "min_propensity": s.propensity.min(),
                    "max_propensity": s.propensity.max(),
                }
            )
        for outcome in ["fracture", "mortality"]:
            for w in [False, True]:
                rows.append(comparison(g, "all", outcome, w))
            if month == 6:
                rows.append(comparison(g, "all", outcome, True, True))
        if month != 6:
            continue
        h = g.loc[~g.dev].merge(primary, on="person", validate="one_to_one")
        np.testing.assert_allclose(h.p_exposed, h.propensity, rtol=1e-10)
        for category, s in [
            ("held", h),
            ("flagged", h.loc[h.flag.eq(1)]),
            ("unflagged", h.loc[h.flag.eq(0)]),
        ]:
            if len(s):
                rows.append(comparison(s, category, "fracture", True))
        no_bmd = g.copy()
        for dev in [True, False]:
            mask = no_bmd.dev.eq(dev)
            p = propensity(no_bmd.loc[~mask], no_bmd.loc[mask], use_bmd=False)
            no_bmd.loc[mask, "weight"] = np.where(
                no_bmd.loc[mask, "treated"].eq(1), 1 - p, p
            )
        for outcome in ["fracture", "mortality"]:
            rows.append(comparison(no_bmd, "without_bmd", outcome, True))
        no_bmd_held = no_bmd.loc[~no_bmd.dev].merge(
            forecast.loc[forecast.method.eq("primary_3000_no_bmd"), ["person", "flag"]],
            on="person",
            validate="one_to_one",
        )
        for flag, label in [(1, "flagged_without_bmd"), (0, "unflagged_without_bmd")]:
            sub = no_bmd_held.loc[no_bmd_held.flag.eq(flag)]
            if len(sub):
                rows.append(comparison(sub, label, "fracture", True))
        for method, f in forecast.groupby("method"):
            s = g.loc[~g.dev].merge(f, on="person", validate="one_to_one")
            for arm in ["both", 0, 1]:
                k = s.loc[s.known & (True if arm == "both" else s.treated.eq(arm))]
                p = np.where(k.treated.eq(1), k.p1, k.p0)
                errors.append(
                    {
                        "method": method,
                        "arm": arm,
                        "eligible": len(s)
                        if arm == "both"
                        else s.treated.eq(arm).sum(),
                        "known": len(k),
                        "observed": k.case.mean(),
                        "forecast": p.mean(),
                        "brier": np.mean((p - k.case) ** 2),
                        "flagged_known": k.flag.sum(),
                        "flagged_eligible": s.flag.sum()
                        if arm == "both"
                        else s.loc[s.treated.eq(arm), "flag"].sum(),
                    }
                )
    save(pd.DataFrame(rows), "risks.csv", write)
    save(pd.DataFrame(errors), "errors.csv", write)
    save(pd.DataFrame(balances), "balance.csv", write)
    save(pd.DataFrame(coverage), "coverage.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
