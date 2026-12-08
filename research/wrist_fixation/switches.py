"""Bound the actual finite-cohort effect of changing the fixed procedure."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, cohort
from evaluate import EARLY
from forecast import save


def allowed(record, procedure):
    """An unobserved potential outcome may take any value on the MHQ scale."""
    if record.arm == procedure and pd.notna(record[EARLY]):
        return record[EARLY], record[EARLY]
    return 0, 100


def switches(cache, write):
    scores = pd.read_csv(HERE / "patient_forecasts.csv")
    choices = pd.read_csv(HERE / "choices.csv").set_index("studyid")
    choices = choices.join(
        cohort(cache, "reserved", [EARLY]).set_index("studyid")[[EARLY]]
    )
    pred = scores.pivot(index="studyid", columns="candidate", values="gan_3000")
    fresh = scores.pivot(
        index="studyid", columns="candidate", values="gan_fresh"
    ).idxmax(axis=1)
    rows = []
    for person, r in choices.loc[choices.gan_3000 != choices.arm_mean].iterrows():
        new_lo, new_hi = allowed(r, r.gan_3000)
        old_lo, old_hi = allowed(r, r.arm_mean)
        rows.append(
            [
                person,
                int(r.active),
                int(r.arm),
                int(r.arm_mean),
                int(r.gan_3000),
                fresh.loc[person],
                pred.loc[person, r.gan_3000] - pred.loc[person, r.arm_mean],
                new_lo - old_hi,
                new_hi - old_lo,
            ]
        )
    changes = pd.DataFrame(
        rows,
        columns=[
            "studyid",
            "active",
            "assigned",
            "fixed",
            "selected",
            "fresh_selected",
            "predicted_gain",
            "min_possible_gain",
            "max_possible_gain",
        ],
    )
    save("switches", changes, write)
    n = len(choices)
    bounds = pd.DataFrame(
        [
            {
                "reserved": n,
                "switches": len(changes),
                "assigned_selected": (changes.assigned == changes.selected).sum(),
                "fresh_choices_changed": (fresh != choices.gan_3000).sum(),
                "scale_only_gain_ceiling": 100 * len(changes) / n,
                "possible_mean_gain_lower": changes.min_possible_gain.sum() / n,
                "possible_mean_gain_upper": changes.max_possible_gain.sum() / n,
                "switches_with_eight_predicted_points": np.count_nonzero(
                    changes.predicted_gain >= 8
                ),
            }
        ]
    )
    save("switch_bounds", bounds, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    switches(a.cache, a.write)
