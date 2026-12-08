"""Compare the profiles actually observed and generated within each fracture class."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort_data import FEATURES, GRID, HERE, french, store
from fit_gait import load_formulation, weights
from infer import LEVELS, STEPS, profile


def diagnose(cache, write):
    d = french(cache, "development", True)
    e = french(cache, "evaluation", True)
    spec = load_formulation()
    rows = []
    for group, event in [("case", 1), ("noncase", 0)]:
        cells = profile(d.loc[d.fracture == event, FEATURES])
        real = np.bincount(cells, minlength=len(GRID))
        for seed in spec["seeds"]:
            with (
                np.load(weights(group, "primary", seed)) as a,
                np.load(weights(group, "challenger", seed)) as b,
            ):
                for key in a:
                    np.testing.assert_array_equal(a[key], b[key])
                for step in STEPS:
                    draw = a[f"draws_{step}"].astype(float) * a["sd"] + a["mean"]
                    idx = profile(np.clip(np.rint(draw), 1, LEVELS))
                    gen = np.bincount(idx, minlength=len(GRID))
                    rows.append(
                        {
                            "class": group,
                            "seed": seed,
                            "step": step,
                            "people": len(cells),
                            "real_profiles": sum(real > 0),
                            "synthetic_profiles": sum(gen > 0),
                            "people_in_omitted_profiles": real[gen == 0].sum(),
                            "total_variation": abs(
                                real / real.sum() - gen / gen.sum()
                            ).sum()
                            / 2,
                        }
                    )
    pred = (
        pd.read_csv(HERE / "profile_forecasts.csv")
        .set_index("profile")
        .hip_primary_3000.to_numpy()[profile(e[FEATURES])]
    )
    bins = []
    for cut in [0.25, 0.5, 0.9]:
        mask = pred >= cut
        bins.append(
            {
                "at_least_predicted_risk": cut,
                "women": mask.sum(),
                "mean_prediction": pred[mask].mean(),
                "fractures": e.fracture[mask].sum(),
                "observed": e.fracture[mask].mean(),
            }
        )
    store(pd.DataFrame(rows), "class_distributions.csv", write)
    store(pd.DataFrame(bins), "high_risk_predictions.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    diagnose(a.cache, a.write)
