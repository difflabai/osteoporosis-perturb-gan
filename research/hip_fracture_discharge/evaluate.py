"""Score frozen early review offers against subsequent hospital and vital records."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from registry import (
    DRUG_DATES,
    EPISODES,
    FRACTURE_END,
    HERE,
    admission,
    outcomes,
    save,
    source,
)


def audit(cache, d, write):
    eligible = d[d.eligible].copy()
    eligible["missing_boxes"] = eligible[["ALN", "ZOL"]].isna().any(axis=1)
    service = [
        "eligible",
        "pool",
        "boxes",
        "dated",
        "documented",
        "missing_boxes",
        "BMD",
        "FLS",
    ]
    save(eligible.groupby("year")[service].sum().reset_index(), "discharge", write)
    save(
        eligible.groupby(["year", "BMD", "FLS"], dropna=False)[service[:6]]
        .sum()
        .reset_index(),
        "services",
        write,
    )
    quarter = eligible.DischargeDate.dt.to_period("Q").astype(str)
    save(
        eligible.groupby(quarter.rename("quarter"))[
            ["eligible", "boxes", "dated", "documented"]
        ]
        .sum()
        .reset_index(),
        "discharge_quarters",
        write,
    )
    sites = [
        "LUMBAR BMD",
        "NECK_BMD",
        "HTOT_BMD",
        "TROCH_BMD",
        "INTER_BMD",
        "WARDS_BMD",
    ]
    extra = pd.read_excel(source(cache), usecols=["ID", "CAL", *sites])
    held = eligible[eligible.held & eligible.pool].merge(
        extra, on="ID", validate="one_to_one"
    )
    held["positive_bmd_value"] = held[sites].gt(0).any(axis=1)
    held["calcitonin_boxes"] = held.CAL.gt(0)
    values = (
        held.groupby(["BMD", "positive_bmd_value"])
        .agg(n=("ID", "size"), with_calcitonin=("calcitonin_boxes", "sum"))
        .reset_index()
    )
    save(values, "measurement_audit", write)
    timing = []
    for col in DRUG_DATES:
        date = d[col]
        flag = d[col.replace("time", "").strip()].eq(1)
        timing.append(
            {
                "field": col,
                "dated": date.notna().sum(),
                "before_admission": date.lt(d.Admissiondate).sum(),
                "in_hospital": date.between(d.Admissiondate, d.DischargeDate).sum(),
                "after_discharge": date.gt(d.DischargeDate).sum(),
                "flag_without_date": (flag & date.isna()).sum(),
                "date_without_flag": (~flag & date.notna()).sum(),
            }
        )
    save(pd.DataFrame(timing), "drug_dates", write)


def bootstrap_weights(g):
    rng = np.random.default_rng(93177)
    weights = np.zeros((4000, len(g)), dtype=np.int16)
    for idx in g.groupby("year").indices.values():
        weights[:, idx] = rng.multinomial(
            len(idx), np.full(len(idx), 1 / len(idx)), size=4000
        )
    return weights


def score(g, write):
    weights = bootstrap_weights(g)
    policies, contrasts, states, density, briers = [], [], [], [], []
    for horizon in [180, 365]:
        case, died, unknown = (
            g[f"{x}{horizon}"].to_numpy() for x in ["event", "died", "unknown"]
        )
        full = 1 - case - died - unknown
        assert full.min() >= 0
        status = g[["year", "BMD"]].assign(
            n=1, cases=case, deaths_first=died, event_free=full, unresolved=unknown
        )
        states.append(
            status.groupby(["year", "BMD"], dropna=False)
            .sum()
            .reset_index()
            .assign(days=horizon)
        )
        for col in [c for c in g if c.startswith("offer_")]:
            method = col.removeprefix("offer_")
            q = g[col].to_numpy()
            primary = g.offer_primary_3000.to_numpy()
            diff = primary - q
            reached = q @ case
            missed = (1 - q) @ case
            policies.append(
                {
                    "days": horizon,
                    "rule": method,
                    "pool": len(g),
                    "reviews": q.sum(),
                    "cases": int(case.sum()),
                    "reached": reached,
                    "missed": missed,
                    "deaths_first_reached": q @ died,
                    "unknown_reached": q @ unknown,
                    "precision": reached / q.sum() if q.sum() else np.nan,
                    "recall": reached / case.sum() if case.sum() else np.nan,
                }
            )
            for flag in [0, 1]:
                keep = g.BMD.eq(flag).to_numpy()
                density.append(
                    {
                        "days": horizon,
                        "rule": method,
                        "bmd": flag,
                        "n": int(keep.sum()),
                        "reviews": q @ keep,
                        "cases": keep @ case,
                        "reached": q @ (keep * case),
                    }
                )
            delta = diff @ case
            boot = weights @ (diff * case)
            low, high = np.quantile(boot, [0.025, 0.975])
            contrasts.append(
                {
                    "days": horizon,
                    "primary_minus": method,
                    "extra_cases": delta,
                    "paired_low": low,
                    "paired_high": high,
                    "unknown_low": delta + np.minimum(diff, 0) @ unknown,
                    "unknown_high": delta + np.maximum(diff, 0) @ unknown,
                    "shared_reviews": primary @ q,
                }
            )
        if horizon == 180:
            for col in [c for c in g if c.startswith("p_")]:
                p = g[col].to_numpy()
                briers.append(
                    {
                        "rule": col[2:],
                        "expected_cases": p.sum(),
                        "observed_cases": case.sum(),
                        "brier_documented": np.mean((p - case) ** 2),
                    }
                )
    for rows, name in [
        (policies, "policies"),
        (contrasts, "contrasts"),
        (density, "bmd_capture"),
        (briers, "errors"),
    ]:
        save(pd.DataFrame(rows), name, write)
    save(pd.concat(states), "states", write)


def timing(g, write):
    dates = g[EPISODES]
    days = dates.sub(g.DischargeDate, axis=0).apply(lambda col: col.dt.days)
    valid = dates.le(FRACTURE_END) & (
        dates.le(g.death, axis=0) | g.death.isna().to_numpy()[:, None]
    )
    valid &= ~(dates.eq(FRACTURE_END) & g.Refracture.eq(0).to_numpy()[:, None])
    rows = []
    for start in [1, 8, 31]:
        case = (valid & days.ge(start) & days.le(180)).any(axis=1).astype(int)
        if start == 1:
            np.testing.assert_array_equal(case, g.event180)
        row = {
            "from_day": start,
            "through_day": 180,
            "cases": case.sum(),
            "cases_without_bmd": case[g.BMD.eq(0)].sum(),
        }
        for name in ["primary_3000", "logistic", "age", "bmd_age"]:
            row[name] = g["offer_" + name] @ case
        rows.append(row)
    save(pd.DataFrame(rows), "timing_sensitivity", write)
    fields = {
        "n": len(g),
        "zero_flag": g.Refracture.eq(0).sum(),
        "zero_at_admin_date": (
            g.Refracture.eq(0) & g[EPISODES[0]].eq(FRACTURE_END)
        ).sum(),
        "zero_with_dated_event": (g.Refracture.eq(0) & g["first"].notna()).sum(),
        "count_above_one": g.Refracture.gt(1).sum(),
        "dated_by_discharge": dates.le(g.DischargeDate, axis=0).any(axis=1).sum(),
        "first_after_death": g.after_death.sum(),
        "unresolved_record": g.unresolved.sum(),
        "flagged_death_without_date": (g.Death_all.eq(1) & g.Deathtime.isna()).sum(),
        "missing_survival_time": g.Survivaltime.isna().sum(),
        "deaths_by_day_30": g.death_days.between(1, 30).sum(),
        "positive_flag_at_admin_date": (
            dates.eq(FRACTURE_END).any(axis=1) & g.Refracture.gt(0)
        ).sum(),
    }
    save(pd.DataFrame([fields]), "date_audit", write)


def evaluate(cache, write):
    d = admission(cache)
    audit(cache, d, write)
    held = d[d.pool & d.held]
    forecasts = pd.read_csv(
        HERE / "forecasts.csv", dtype={"key": str}, float_precision="round_trip"
    )
    assert set(held.key) == set(forecasts.key)
    g = (
        outcomes(cache, held)
        .merge(forecasts, on=["key", "year"], validate="one_to_one")
        .sort_values("key")
        .reset_index(drop=True)
    )
    score(g, write)
    timing(g, write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    evaluate(args.cache, args.write)
