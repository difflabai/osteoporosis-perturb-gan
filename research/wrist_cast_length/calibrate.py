"""Explore calibration from separate younger Brazilian patients after the primary test."""

import argparse

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit
from sklearn.metrics import roc_auc_score
from source import HERE, table


def calibrate(write):
    observed = pd.read_csv(HERE / "observations.csv").dropna(subset=["tilt_over10"])
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    d = observed.merge(
        forecasts[["id", "logistic", "primary_3000"]], on="id", validate="one_to_one"
    )
    young, older = d.loc[d.age.lt(65)], d.loc[d.age.ge(65)]
    local = (young.tilt_over10.sum() + 0.5) / (len(young) + 1)
    rows = []
    for method in ["logistic", "primary_3000", "local_rate"]:
        if method == "local_rate":
            offset = np.nan
            p = np.full(len(older), local)
        else:
            z = logit(young[method].to_numpy())
            offset = brentq(
                lambda intercept, scores: expit(scores + intercept).mean() - local,
                -20,
                20,
                args=(z,),
            )
            p = expit(logit(older[method].to_numpy()) + offset)
        y = older.tilt_over10.to_numpy()
        rows.append(
            [
                method,
                len(young),
                young.tilt_over10.sum(),
                local,
                offset,
                len(y),
                y.mean(),
                p.mean(),
                np.mean((p - y) ** 2),
                roc_auc_score(y, p),
            ]
        )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "method",
                "calibration_n",
                "calibration_events",
                "smoothed_local_rate",
                "log_odds_offset",
                "older_n",
                "observed_older",
                "predicted_older",
                "brier",
                "auc",
            ],
        ),
        "local_calibration.csv",
        write,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    calibrate(parser.parse_args().write)
