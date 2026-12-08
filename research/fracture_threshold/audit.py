"""Verify counts, censoring calculations and the local linear contrast independently."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, HORIZON, baseline, endpoint, followup, table


def verify(cache, write):
    held = baseline(cache).query("held")
    held = held.join(followup(cache, held.index))
    recorded = (
        pd.read_csv(HERE / "followup_counts.csv")
        .query("window=='primary'")
        .set_index("eligible")
    )
    published = (
        pd.read_csv(HERE / "threshold_contrasts.csv")
        .query("window=='primary'")
        .set_index("measure")
    )
    predictions = pd.read_csv(HERE / "forecasts.csv", index_col="workbook_row")
    t, status = endpoint(held)
    audit = pd.DataFrame(
        {
            "workbook_row": held.index,
            "followup_fracture_months": t,
            "fracture_status": status,
            "followup_death_months": held.death_month,
            "died": held.died,
            "fracture_by24": (t <= HORIZON) & (status == 1),
            "lost_before24": (t < HORIZON) & (status == 0),
        }
    )
    table("held_followup.csv", audit, write)
    for side, g in held[held.distance.abs() <= 0.5].groupby("eligible"):
        t, status = endpoint(g)
        n = len(g)
        # Direct product-limit sums at distinct event times. Same-time events
        # and administrative losses share the risk set in the IPCW calculation.
        event_terms = np.zeros(n)
        G = 1.0
        aj = 0.0
        S = 1.0
        for time in sorted(set(t[t <= HORIZON])):
            risk = np.count_nonzero(t >= time)
            here = t == time
            event = here & (status == 1)
            aj += S * event.sum() / risk
            S *= 1 - np.count_nonzero(here & (status != 0)) / risk
            event_terms[event] = 1 / G
            G *= 1 - np.count_nonzero(here & (status == 0)) / risk
        proportion = recorded.loc[side, "two_year_incidence"]
        np.testing.assert_allclose(proportion, event_terms.mean(), atol=1e-10)
        # With ties handled in a different order the AJ estimator can differ slightly.
        assert abs(aj - proportion) < 0.001
        d = g.distance.to_numpy()
        A = np.column_stack([np.ones(n), d])
        weights = np.sqrt(1 - np.abs(d) / 0.5)
        side_column = "eligible_intercept" if side else "ineligible_intercept"
        for measure, target in [
            ("recommend", g.recommend),
            ("fracture", event_terms),
            (
                "fracture_primary_3000",
                event_terms - predictions.loc[g.index, "primary_3000"],
            ),
        ]:
            coeff = np.linalg.lstsq(A * weights[:, None], weights * target, rcond=None)[
                0
            ][0]
            np.testing.assert_allclose(
                published.loc[measure, side_column], coeff, atol=1e-9
            )
        print(
            "eligible" if side else "ineligible",
            n,
            "AJ risk",
            round(aj, 6),
            "IPCW risk",
            round(proportion, 6),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    verify(a.cache, a.write)
