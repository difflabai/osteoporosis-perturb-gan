"""Check alternative event time origins and actual support for safety assessments."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from data import HERE, landmark, records, save, source
from evaluate import comparison
from predict import propensity
from scipy.stats import beta


def alternatives(d):
    yield "entry_month", d
    missing = d.incident_flag.eq(1) & ~np.isfinite(d.fracture)
    yield "omit_undated", d.loc[~missing].copy()
    # If the missing incident fracture occurred within the observation window.
    early = d.copy()
    early.loc[missing, "fracture"] = 7.0
    yield "undated_event_month_7", early
    dose = d.copy()
    users = dose.ever.eq(1) & dose.incident_flag.eq(1) & dose.fx_month.notna()
    dated = dose.loc[users, "start"] + dose.loc[users, "fx_month"]
    inconsistent = dated.gt(dose.loc[users, "end"] + 1)
    dose.loc[users, "fracture"] = np.minimum(dated, dose.loc[users, "end"])
    yield "dose_month_omit_inconsistent", dose.drop(index=dated.index[inconsistent])
    yield "dose_month_cap_at_end", dose
    yield "omit_dose_after_exit", d.loc[~(d.ever.eq(1) & d.start.gt(d.end))]


def assess(cache, write):
    d = records(cache, "all")
    primary = (
        pd.read_csv(HERE / "forecasts.csv")
        .query("method=='primary_3000'")
        .set_index("person")
    )
    rows = []
    for variant, frame in alternatives(d):
        g = landmark(frame)
        g["month"] = 6
        for dev in [True, False]:
            mask = g.dev.eq(dev)
            p = propensity(g.loc[~mask], g.loc[mask])
            g.loc[mask, "weight"] = np.where(g.loc[mask, "treated"].eq(1), 1 - p, p)
        k = g.loc[~g.dev & g.known].join(primary[["p0", "p1"]], on="person")
        brier = np.mean((np.where(k.treated.eq(1), k.p1, k.p0) - k.case) ** 2)
        rows.append(
            {
                "time_assumption": variant,
                "held_brier": brier,
                **comparison(g, "all", "fracture", True),
            }
        )
    save(pd.DataFrame(rows), "timing_sensitivity.csv", write)
    calcium = pd.read_excel(source(cache), usecols=["ID", "cCa"]).rename(
        columns={"ID": "id"}
    )
    g = (
        landmark(d)
        .loc[lambda x: ~x.dev]
        .merge(calcium, on="id", validate="one_to_one")
        .join(primary.flag, on="person", validate="one_to_one")
    )
    coverage = []
    for name, sample in [
        ("held", g),
        ("flagged", g.loc[g.flag.eq(1)]),
        ("unflagged", g.loc[g.flag.eq(0)]),
    ]:
        for arm, sub in sample.groupby("treated"):
            n, known, events = len(sub), int(sub.known.sum()), int(sub.case.sum())
            possible = events + n - known
            # Conservative marginal envelope: allow each unknown to be a case or a noncase.
            lower = 0 if events == 0 else beta.ppf(0.025, events, n - events + 1)
            upper = 1 if possible == n else beta.ppf(0.975, possible + 1, n - possible)
            coverage.append(
                {
                    "group": name,
                    "started": arm,
                    "n": n,
                    "events": events,
                    "unresolved": n - known,
                    "worst_case_fraction": possible / n,
                    "lower_with_sampling": lower,
                    "upper_with_sampling": upper,
                }
            )
    save(pd.DataFrame(coverage), "held_event_support.csv", write)
    counts = []
    for name, s in [
        ("all_eligible", g),
        ("flagged", g.loc[g.flag.eq(1)]),
        ("flagged_women_65_plus", g.loc[g.flag.eq(1) & g.female.eq(1) & g.age.ge(65)]),
    ]:
        ca = s.cCa.round(2)
        counts.append(
            {
                "group": name,
                "n": len(s),
                "below_7_5": ca.lt(7.5).sum(),
                "7_5_to_below_8_5": (ca.ge(7.5) & ca.lt(8.5)).sum(),
                "exactly_8_5": ca.eq(8.5).sum(),
                "above_8_5": ca.gt(8.5).sum(),
            }
        )
    save(pd.DataFrame(counts), "calcium_coverage.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    assess(a.cache, a.write)
