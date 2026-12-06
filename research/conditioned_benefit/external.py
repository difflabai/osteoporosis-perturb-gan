"""Compare frozen forecasts with independent early walking rehabilitation outcomes."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t

ROOT = Path(__file__).resolve().parent
STUDY = json.loads((ROOT / "smart_walker.json").read_text())
N = np.array([STUDY["n_active"], STUDY["n_comparator"]])


def welch(name, means, deviations):
    v = np.asarray(deviations) ** 2 / N
    df = v.sum() ** 2 / (v**2 / (N - 1)).sum()
    difference = means[0] - means[1]
    margin = t.ppf(0.975, df) * np.sqrt(v.sum())
    return dict(
        endpoint=name,
        estimate=difference,
        lower95=difference - margin,
        upper95=difference + margin,
    )


def baseline_adjusted(data):
    # Paired change SD recovers each arm's cross-product without participant reconstruction.
    cov = (data.before_sd**2 + data.after_sd**2 - data.change_sd**2) / 2
    if (cov.abs() > data.before_sd * data.after_sd).any():
        raise ValueError("Inconsistent paired variances")
    sxx = np.dot(N - 1, data.before_sd**2)
    sxy = np.dot(N - 1, cov)
    syy = np.dot(N - 1, data.after_sd**2)
    slope = sxy / sxx
    dx = data.before.iloc[0] - data.before.iloc[1]
    difference = data.after.iloc[0] - data.after.iloc[1] - slope * dx
    df = N.sum() - 3
    mse = (syy - sxy * slope) / df
    margin = t.ppf(0.975, df) * np.sqrt(mse * ((1 / N).sum() + dx**2 / sxx))
    return dict(
        endpoint="Baseline-adjusted discharge Barthel",
        estimate=difference,
        lower95=difference - margin,
        upper95=difference + margin,
    )


def main():
    data = pd.DataFrame(STUDY["barthel"]).T.loc[["active", "comparator"]]
    clinical = [
        welch("Difference in Barthel change", data.change.to_numpy(), data.change_sd),
        welch("Discharge Barthel", data.after.to_numpy(), data.after_sd),
        baseline_adjusted(data),
    ]
    for name, values in STUDY["other_changes"].items():
        clinical.append(
            welch(
                name,
                [values["active"], values["comparator"]],
                [values["active_sd"], values["comparator_sd"]],
            )
        )
    pd.DataFrame(clinical).to_csv(
        ROOT / "external_effects.csv", index=False, float_format="%.12g"
    )
    # Both source folds lacked support for subgroup forecasts, leaving a single group per arm.
    source = pd.read_csv(ROOT / "contrasts.csv")
    if set(source.group) != {"pooled"}:
        raise ValueError("A stratified fit requires external baseline counts")
    source = source.groupby("method")[
        ["predicted_active", "predicted_comparator"]
    ].mean()
    rows = []
    target = clinical[0]["estimate"]
    for row in source.itertuples():
        difference = row.predicted_active - row.predicted_comparator
        rows.append(
            dict(
                method=row.Index,
                predicted_active=row.predicted_active,
                predicted_comparator=row.predicted_comparator,
                predicted_contrast=difference,
                absolute_contrast_error=abs(difference - target),
            )
        )
    rows.append(
        dict(
            method="zero difference",
            predicted_active=np.nan,
            predicted_comparator=np.nan,
            predicted_contrast=0,
            absolute_contrast_error=abs(target),
        )
    )
    pd.DataFrame(rows).to_csv(
        ROOT / "external_forecasts.csv", index=False, float_format="%.12g"
    )


if __name__ == "__main__":
    main()
