"""Reconstruct risk time before and after initiation from the cohort dates."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from data import ADJUST, records, save
from statsmodels.duration.hazard_regression import PHReg


def intervals(d, outcome, dynamic):
    rows = []
    for r in d.itertuples():
        enter = max(0, r.dialysis)
        stop = min(r.fracture, r.end) if outcome == "fracture" else r.end
        event = (r.fracture <= r.end) if outcome == "fracture" else bool(r.death_flag)
        if stop <= enter:
            continue
        pieces = [(enter, stop, int(r.ever), event)]
        if dynamic:
            if enter < r.start < stop:
                pieces = [
                    (enter, np.nextafter(r.start, -np.inf), 0, False),
                    (r.start, stop, 1, event),
                ]
            else:
                pieces = [
                    (enter, stop, int(r.start <= enter or r.start == stop), event)
                ]
                # If the first dose and last observation coincide, its preceding time is unexposed.
                if r.start == stop and stop > enter:
                    pieces = [
                        (enter, np.nextafter(stop, -np.inf), 0, False),
                        (np.nextafter(stop, -np.inf), stop, 1, event),
                    ]
        for a, b, arm, observed in pieces:
            rows.append(
                {
                    "person": r.person,
                    "a": a,
                    "b": b,
                    "exposure": arm,
                    "event": int(observed),
                    **{k: getattr(r, k) for k in ADJUST},
                }
            )
    return pd.DataFrame(rows)


def timing(cache, write):
    d = records(cache, "all")
    rows = []
    for outcome in ["fracture", "mortality"]:
        for dynamic in [False, True]:
            q = intervals(d, outcome, dynamic)
            for label, terms in [
                ("unadjusted", []),
                ("baseline", ADJUST),
                ("without_bmd", [k for k in ADJUST if k != "bmd"]),
            ]:
                s = q.dropna(subset=terms)
                cov = s[["exposure", *terms]]
                model = PHReg(s.b, cov, status=s.event, entry=s.a, ties="breslow").fit()
                lo, hi = np.exp(model.conf_int()[0])
                pt = (s.b - s.a) / 12
                rows.append(
                    {
                        "endpoint": outcome,
                        "exposure": "time_updated" if dynamic else "ever",
                        "adjustment": label,
                        "people": s.person.nunique(),
                        "unexposed_years": pt[s.exposure.eq(0)].sum(),
                        "exposed_years": pt[s.exposure.eq(1)].sum(),
                        "unexposed_events": s.loc[s.exposure.eq(0), "event"].sum(),
                        "exposed_events": s.loc[s.exposure.eq(1), "event"].sum(),
                        "hr": np.exp(model.params[0]),
                        "lo": lo,
                        "hi": hi,
                    }
                )
    save(pd.DataFrame(rows), "time_updated.csv", write)
    ever = d.loc[d.ever.eq(1)]
    audit = {
        "n": len(d),
        "ever": len(ever),
        "incident_flag": int(d.incident_flag.sum()),
        "broad_fracture_flag": int(d.any_fracture.sum()),
        "fracture_month_present": int(d.fx_month.notna().sum()),
        "timed_incident": int(np.isfinite(d.fracture).sum()),
        "incident_without_valid_month": int(
            (d.incident_flag.eq(1) & ~np.isfinite(d.fracture)).sum()
        ),
        "month_without_incident_flag": int(
            (d.incident_flag.eq(0) & d.fx_month.notna()).sum()
        ),
        "fracture_after_followup": int(
            (d.incident_flag.eq(1) & d.fx_month.gt(d.end)).sum()
        ),
        "death": int(d.death_flag.sum()),
        "dialysis_after_entry": int(d.dialysis.gt(0).sum()),
        "dose_before_entry": int(ever.start.lt(0).sum()),
        "dose_at_entry": int(ever.start.eq(0).sum()),
        "dose_after_entry": int(ever.start.gt(0).sum()),
        "dose_after_six_months": int(ever.start.gt(6).sum()),
        "dose_after_followup": int(ever.start.gt(ever.end).sum()),
        "later_dose_median_months": ever.loc[ever.start.gt(0), "start"].median(),
        "incident_fracture_on_or_after_first_dose": int(
            (np.isfinite(ever.fracture) & (ever.start <= ever.fracture)).sum()
        ),
        "first_fracture_before_first_dose": int((ever.fracture < ever.start).sum()),
    }
    save(pd.DataFrame([audit]), "source_audit.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    timing(a.cache, a.write)
