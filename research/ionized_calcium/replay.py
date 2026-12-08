"""Restore the archived generators and evaluate fresh latent draws on all cohorts."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from evaluate import captured, frozen
from fit_calcium import load_formulation, weight
from fit_joint import restore_draws as sample
from forecast import from_draws
from hospital import eicu, mimic
from inputs import FEATURES, save, survey


def replay(cache, write):
    torch.set_num_threads(1)
    spec = load_formulation()
    cohorts = {
        "survey": survey(cache, 2, True),
        "mimic": mimic(cache, True),
        "eicu": eicu(cache, True),
    }
    summary = []
    for variant in spec["variants"]:
        predictions = {name: [] for name in cohorts}
        for seed in spec["seeds"]:
            with np.load(weight(variant, seed)) as a:
                draws = sample(a, spec, variant, seed)
                for name, d in cohorts.items():
                    x = d[FEATURES].to_numpy(float)
                    predictions[name].append([from_draws(a, v, x) for v in draws])
        for name, d in cohorts.items():
            original, fresh = np.mean(predictions[name], axis=0)
            expected = frozen(cache, name, d)[
                [f"mean_{variant}_3000", f"risk_{variant}_3000"]
            ]
            np.testing.assert_allclose(original, expected, atol=1e-10, rtol=0)
            low = d.ion.to_numpy() < 1.15
            summary.append(
                {
                    "cohort": name,
                    "variant": variant,
                    "mean_abs_change_in_probability": abs(
                        original[:, 1] - fresh[:, 1]
                    ).mean(),
                    "fresh_mae": abs(fresh[:, 0] - d.ion).mean(),
                    "fresh_found": captured(fresh[:, 1], low, len(low) // 4),
                }
            )
    save(pd.DataFrame(summary), "fresh_inference.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    replay(a.cache, a.write)
