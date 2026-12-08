"""Restore each source generator and check final arm effects under fresh noise."""

import argparse
import sys

import numpy as np
import pandas as pd
import torch

from fit_steroid import archive, load_formulation
from forecast import longer, mass
from source import ARMS, HERE, SITES, save

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from fit_joint import restore_draws


def replay(write):
    torch.set_num_threads(1)
    spec = load_formulation()
    frozen = pd.read_csv(HERE / "source_mass.csv")
    forecasts = pd.read_csv(HERE / "forecast_risks.csv")
    rows = []
    for site in SITES:
        for variant in spec["variants"]:
            method = f"{variant}_3000"
            distributions = []
            for arm in ARMS:
                seeds = []
                for seed in spec["seeds"]:
                    with np.load(archive(site, arm, variant, seed)) as a:
                        seeds.append(
                            [
                                mass(a, draw)
                                for draw in restore_draws(a, spec, variant, seed)
                            ]
                        )
                orig, fresh = np.mean(seeds, axis=0)
                expected = frozen[
                    (frozen.site == site)
                    & (frozen.arm == arm)
                    & (frozen.method == method)
                ].iloc[0]
                np.testing.assert_allclose(
                    orig,
                    expected[
                        ["none", "only_lesser_category", "higher_category"]
                    ].to_numpy(float),
                    atol=1e-12,
                )
                distributions.append([orig, fresh])
            for ep, col in [(site, 0), (site + "_subset", 2)]:
                p = np.array(distributions)[:, :, col]
                if col == 0:
                    p = 1 - p
                for mo in (18, 24, 36):
                    t, c = longer(p, mo)
                    old, new = 100 * (c - t)
                    expected = forecasts[
                        (forecasts.method == method)
                        & (forecasts.endpoint == ep)
                        & (forecasts.months == mo)
                    ].iloc[0]
                    np.testing.assert_allclose(
                        [t[0], c[0], old],
                        expected[
                            ["teriparatide_risk", "oral_bp_risk", "benefit_per100"]
                        ].to_numpy(float),
                        atol=1e-12,
                    )
                    rows.append(
                        {
                            "endpoint": ep,
                            "setting": variant,
                            "months": mo,
                            "original_benefit_per100": old,
                            "fresh_benefit_per100": new,
                        }
                    )
    save(pd.DataFrame(rows), "fresh_effects.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    replay(p.parse_args().write)
