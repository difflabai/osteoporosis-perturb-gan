"""Check whether the observed FRS level 3–4 reversal is precise in either province."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import norm
from source import HERE, table


def wilson(k, n):
    z = norm.ppf(0.975)
    p = k / n
    center = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return p, center - half, center + half


def assess(write):
    data = pd.read_csv(HERE / "validation.csv")
    rows = []
    for province in ["BC", "MB"]:
        d = data[data.province == province].set_index("level")
        total = d.province_total.iloc[0]
        rest = d.drop([3, 4])
        a, b = d.loc[3], d.loc[4]
        pairs = []
        for n3 in range(int(a.n_low), int(a.n_high) + 1):
            for n4 in range(int(b.n_low), int(b.n_high) + 1):
                if not rest.n_low.sum() <= total - n3 - n4 <= rest.n_high.sum():
                    continue
                p, l, u = wilson(a.hip, n3)
                q, v, w = wilson(b.hip, n4)
                delta = p - q
                pairs.append(
                    [
                        delta,
                        delta - np.hypot(p - l, w - q),
                        delta + np.hypot(u - p, q - v),
                    ]
                )
        vals = np.array(pairs) * 100
        rows.append(
            (
                province,
                int(a.hip),
                int(b.hip),
                vals[:, 0].min(),
                vals[:, 0].max(),
                vals[:, 1].min(),
                vals[:, 2].max(),
            )
        )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "province",
                "level3_hip",
                "level4_hip",
                "risk_difference_low_pp",
                "risk_difference_high_pp",
                "newcombe_95_low_pp",
                "newcombe_95_high_pp",
            ],
        ),
        "middle_levels.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    assess(p.parse_args().write)
