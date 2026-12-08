"""Freeze arm risks and incremental fracture benefits at both target horizons."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from fit_steroid import archive, load_formulation
from source import ARMS, SITES, WEIGHTS, read, save

PRIMARY = "primary_3000"


def mass(a, draw):
    raw = draw.ravel().astype(float) * a["sd"].item() + a["mean"].item()
    counts = np.bincount(np.digitize(raw, [0.5, 1.5]), minlength=3) / WEIGHTS
    return counts / counts.sum()


def longer(p, months):
    return 1 - (1 - p) ** (months / 24)


def forecasts(cache, write):
    spec = load_formulation()
    source = read(cache)
    categories = []
    for site in SITES:
        for arm in ARMS:
            qty = source[site, arm]
            methods = {"empirical": qty / qty.sum()}
            for variant in spec["variants"]:
                steps = {k: [] for k in (750, 1500, 3000)}
                for seed in spec["seeds"]:
                    with np.load(archive(site, arm, variant, seed)) as a:
                        np.testing.assert_array_equal(
                            np.bincount(a["train_ids"], minlength=3), qty * WEIGHTS
                        )
                        for step, each in steps.items():
                            each.append(mass(a, a[f"draws_{step}"]))
                for step, each in steps.items():
                    methods[f"{variant}_{step}"] = np.mean(each, axis=0)
            for method, m in methods.items():
                categories.append(
                    {
                        "site": site,
                        "arm": arm,
                        "method": method,
                        "none": m[0],
                        "only_lesser_category": m[1],
                        "higher_category": m[2],
                    }
                )
    f = pd.DataFrame(categories)
    save(f, "source_mass.csv", write)
    rows = []
    for (site, method), group in f.groupby(["site", "method"], sort=False):
        g = group.set_index("arm").loc[list(ARMS)]
        for endpoint, risks in [
            (site, (1 - g.none).to_numpy()),
            (site + "_subset", g.higher_category.to_numpy()),
        ]:
            models = {method: risks}
            if method == "empirical":
                active, control = risks
                models["no_added_effect"] = np.array([control, control])
                mid = 1 - np.exp(-np.sqrt(np.log1p(-active) * np.log1p(-control)))
                models["half_log_hazard"] = np.array([mid, control])
            for name, p24 in models.items():
                for months in (18, 24, 36):
                    t, c = longer(p24, months)
                    rows.append(
                        {
                            "endpoint": endpoint,
                            "method": name,
                            "months": months,
                            "teriparatide_risk": t,
                            "oral_bp_risk": c,
                            "benefit_per100": 100 * (c - t),
                        }
                    )
    save(pd.DataFrame(rows), "forecast_risks.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecasts(a.cache, a.write)
