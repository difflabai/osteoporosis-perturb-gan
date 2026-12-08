"""Reproduce final forecasts from archived weights and measure fresh sampling noise."""

import argparse

import numpy as np
import pandas as pd
import torch
from cohort_data import HERE, store
from fit_gait import load_formulation, weights
from fit_joint import restore_draws
from infer import density_readout, hip_risk, profile_mass


def replay(write):
    torch.set_num_threads(1)
    spec = load_formulation()
    frozen = pd.read_csv(HERE / "profile_forecasts.csv")
    out = frozen[["profile"]].copy()
    for variant in spec["variants"]:
        risks = []
        densities = []
        for seed in spec["seeds"]:
            masses = {}
            sizes = {}
            for group in ["case", "noncase", "density"]:
                with np.load(weights(group, variant, seed)) as a:
                    old, new = restore_draws(a, spec, variant, seed)
                    if group == "density":
                        densities.append([density_readout(a, x) for x in [old, new]])
                    else:
                        masses[group] = np.array(
                            [profile_mass(a, x) for x in [old, new]]
                        )
                        sizes[group] = len(a["train_ids"])
            risks.append(
                hip_risk(
                    masses["case"],
                    masses["noncase"],
                    sizes["case"] / sum(sizes.values()),
                )
            )
        old, new = np.mean(densities, axis=0)
        name = f"density_{variant}_3000"
        np.testing.assert_allclose(
            old, frozen[[name, name + "_mean"]], rtol=0, atol=1e-10
        )
        out[name] = new[:, 0]
        out[name + "_mean"] = new[:, 1]
        old, new = np.mean(risks, axis=0)
        name = f"hip_{variant}_3000"
        np.testing.assert_allclose(old, frozen[name], rtol=0, atol=1e-10)
        out[name] = new
    store(out, "fresh_forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    replay(p.parse_args().write)
