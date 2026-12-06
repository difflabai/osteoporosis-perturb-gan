"""Enumerate the two randomized arm counts to check the sparse-fracture approximation."""

import json
import numpy as np
import pandas as pd
from scipy.stats import binom
from evaluate import ROOT, Z


def main():
    spec = json.loads((ROOT / "observed.json").read_text())
    design = json.loads((ROOT / "design.json").read_text())
    margin = design["primary_margin"]
    fc = pd.read_csv(ROOT / "forecasts.csv").set_index("method")
    (_, n), (_, m) = spec["counts"]
    stop = np.arange(n + 1)[:, None]
    keep = np.arange(m + 1)[None, :]
    # Apply a half-count to every cell throughout enumeration, including zero events.
    estimate = np.log(((stop + 0.5) / (n + 1)) / ((keep + 0.5) / (m + 1)))
    se = np.sqrt(1 / (stop + 0.5) - 1 / (n + 1) + 1 / (keep + 0.5) - 1 / (m + 1))
    rows = []
    for p in [0.01, 0.03, 0.10]:
        for true_ratio in [1.0, margin]:
            prob = binom.pmf(stop, n, p * true_ratio) * binom.pmf(keep, m, p)
            if not np.isclose(prob.sum(), 1):
                raise ValueError("Binomial count grid lost probability mass")
            for method in ["new_trial_only", "zero", "same", "primary"]:
                center = 0.0 if method == "new_trial_only" else fc.at[method, "center"]
                ratio = (
                    0.0
                    if method == "new_trial_only"
                    else np.minimum(
                        design["primary_cap"], (se / fc.at[method, "unit"]) ** 2
                    )
                )
                upper = (estimate + ratio * center) / (1 + ratio) + Z * se / np.sqrt(
                    1 + ratio
                )
                calibrated = estimate + Z * se
                rows.append(
                    dict(
                        continued_risk=p,
                        true_ratio=true_ratio,
                        method=method,
                        clearance=prob[upper < np.log(margin)].sum(),
                        calibrated_clearance=prob[calibrated < np.log(margin)].sum(),
                    )
                )
    pd.DataFrame(rows).to_csv(
        ROOT / "sensitivity.csv", index=False, float_format="%.12g"
    )


if __name__ == "__main__":
    main()
