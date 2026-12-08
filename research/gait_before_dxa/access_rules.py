"""Compare gait-optional routes at the same examination capacity."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort_data import CUT, FEATURES, GRID, HERE, store, us
from infer import allocate, profile

RULES = ["requires_walk", "optional_gait", "age_bmi", "optional_particle", "age_only"]


def predict(cache):
    d = us(cache, 2)
    train = us(cache, 1).query("available")
    count = np.bincount(profile(train[FEATURES]), minlength=len(GRID)) + 0.5
    table = pd.read_csv(HERE / "profile_forecasts.csv").sort_values("profile")
    out = pd.DataFrame(index=d.index)
    for row in d.itertuples():
        compatible = (GRID.age_band == row.age_band).to_numpy()
        if row.bmi_measured:
            compatible &= (GRID.bmi_band == row.bmi_band).to_numpy()
        if row.gait_measured:
            compatible &= (GRID.gait_band == row.gait_band).to_numpy()
        w = count[compatible]
        for method, col in [
            ("optional_gait", "density_logistic"),
            ("optional_particle", "density_primary_3000"),
        ]:
            out.loc[row.Index, method] = np.average(
                table.loc[compatible, col], weights=w
            )
        no_gait = (GRID.age_band == row.age_band).to_numpy()
        if row.bmi_measured:
            no_gait &= (GRID.bmi_band == row.bmi_band).to_numpy()
        out.loc[row.Index, "age_bmi"] = np.average(
            table.loc[no_gait, "density_no_gait"], weights=count[no_gait]
        )
    out["requires_walk"] = out.optional_gait.where(d.available, -1.0)
    out["age_only"] = d.age_band
    # Tiny arithmetic differences between marginalizations cannot break risk ties.
    return out.round(11).reset_index()


def score(cache, write):
    d = us(cache, 2, True)
    forecasts = pd.read_csv(HERE / "access_forecasts.csv").set_index("id").loc[d.index]
    missing = d.density.isna().to_numpy()
    known = (d.density <= CUT).to_numpy()
    rows = []
    contrasts = []
    for k in [130, len(d) // 4]:
        allocations = {m: allocate(forecasts[m], k) for m in RULES}
        for name, w in allocations.items():
            rows.append(
                {
                    "method": name,
                    "n": len(d),
                    "slots": k,
                    "confirmed_low": known.sum(),
                    "unevaluated": missing.sum(),
                    "found": w @ known,
                    "selected_no_walk": w @ ~d.gait_measured,
                    "found_no_walk": w @ (known & ~d.gait_measured),
                    "selected_unknown": w @ missing,
                }
            )
            # Sharp bounds on the expected yield difference for arbitrary missing labels
            # accounting for each woman's shared missing scan under the two decisions.
            for comp in RULES:
                if comp == name:
                    continue
                delta = w - allocations[comp]
                measured = delta @ known
                contrasts.append(
                    {
                        "method": name,
                        "comparator": comp,
                        "slots": k,
                        "observed_difference": measured,
                        "worst_missing_difference": measured
                        + np.minimum(delta[missing], 0).sum(),
                        "best_missing_difference": measured
                        + np.maximum(delta[missing], 0).sum(),
                    }
                )
    store(pd.DataFrame(rows), "access_yields.csv", write)
    store(pd.DataFrame(contrasts), "access_bounds.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["predict", "score"])
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    if a.action == "predict":
        store(predict(a.cache), "access_forecasts.csv", a.write)
    else:
        score(a.cache, a.write)
