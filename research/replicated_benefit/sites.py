"""Bound hip-only outcomes from the combined site shown in FOSIT Figure 3."""

from itertools import product

import numpy as np
import pandas as pd
from forecast import ROOT
from scipy.stats import fisher_exact


def main():
    arms = (
        pd.read_csv(ROOT / "fosit.csv").set_index("arm").loc[["alendronate", "placebo"]]
    )
    n, m = arms.randomized
    # The approximate bar readings distinguish adjacent counts (~0.105% per event).
    maximum = np.rint(arms.hip_or_femur_figure_percent * arms.randomized / 100).astype(
        int
    )
    rows = []
    for a, b in product(range(maximum.iloc[0] + 1), range(maximum.iloc[1] + 1)):
        rows.append(
            {
                "active_hip_events": a,
                "active_total": n,
                "control_hip_events": b,
                "control_total": m,
                "averted_per_1000": 1000 * (b / m - a / n),
                "one_sided_fisher_p": fisher_exact(
                    [[a, n - a], [b, m - b]], alternative="less"
                ).pvalue,
            }
        )
    pd.DataFrame(rows).to_csv(
        ROOT / "hip_bounds.csv", index=False, float_format="%.15g"
    )


if __name__ == "__main__":
    main()
