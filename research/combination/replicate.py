"""Absolute effects of offering supplements on confirmed fractures in two distinct trials."""

import sys

import numpy as np
import pandas as pd
from regimen import ROOT
from scipy.stats import binomtest

sys.path.append(str(ROOT.parent))
from dose_retention.evaluate import mover


def main():
    data = pd.read_csv(ROOT / "confirmed_fractures.csv")
    estimates = []
    for trial, study in data.groupby("trial", sort=False):
        coefficients, risks, intervals = [], [], []
        for _, block in study.groupby("stratum", sort=False):
            if set(block.arm) != {"both", "neither"} or len(block) != 2:
                raise ValueError("Expected one pair of randomized arms per stratum")
            weight = block.participants.sum() / study.participants.sum()
            for row in block.itertuples():
                coefficients.append(weight if row.arm == "both" else -weight)
                risks.append(row.events / row.participants)
                intervals.append(
                    binomtest(row.events, row.participants).proportion_ci(
                        method="wilson"
                    )
                )
        w, r, ci = map(np.array, (coefficients, risks, intervals))
        lo, hi = mover(w, r, ci)
        estimates.append(
            {
                "trial": trial,
                "participants": study.participants.sum(),
                "both_rate": w[w > 0] @ r[w > 0],
                "neither_rate": -w[w < 0] @ r[w < 0],
                "difference": w @ r,
                "lower95": lo,
                "upper95": hi,
            }
        )
    pd.DataFrame(estimates).to_csv(
        ROOT / "replication.csv", index=False, float_format="%.12g"
    )


if __name__ == "__main__":
    main()
