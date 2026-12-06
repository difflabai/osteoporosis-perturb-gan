"""Secondary duration-adjusted fracture forecasts at two and six nominal years."""

import numpy as np
import pandas as pd
from analyze import ARMS, ROOT, mean_se, score_vectors, write
from model import observed_rows
from scipy.stats import norm


def rescale(ranks, ratio):
    # Each cumulative event (hip; any fracture) has its own constant marginal hazard.
    cdf = ranks.cumsum(axis=1)[:, :-1]
    adjusted = -np.expm1(ratio * np.log1p(-cdf))
    return np.diff(
        np.column_stack([np.zeros(len(ranks)), adjusted, np.ones(len(ranks))]), axis=1
    )


def freeze():
    source = observed_rows(pd.read_csv(ROOT / "source.csv"))
    counts = source.to_numpy() + 0.5
    prob = counts / counts.sum(axis=1, keepdims=True)
    rows = []
    for trial, years in [("HORIZON RFT", 2), ("Reid 2018", 6)]:
        adjusted = rescale(prob, years / 3)
        for arm, values in zip(ARMS, adjusted, strict=True):
            rows.append(
                {
                    "trial": trial,
                    "years": years,
                    "arm": arm,
                    **dict(zip(source.columns, values, strict=True)),
                }
            )
    write("duration_forecasts", rows)


def score():
    trials = pd.read_csv(ROOT / "trials.csv")
    predicted = pd.read_csv(ROOT / "duration_forecasts.csv")
    levels = predicted.columns[3:].tolist()
    primary = (
        pd.read_csv(ROOT / "forecasts.csv")
        .query('method=="primary_soft"')
        .set_index("arm")
        .loc[list(ARMS), levels]
        .to_numpy()
    )
    reports = []
    for trial, frame in predicted.groupby("trial", sort=False):
        ns = (
            trials.loc[trials.trial == trial]
            .set_index("arm")
            .loc[list(ARMS), levels]
            .to_numpy()
        )
        duration = frame.set_index("arm").loc[list(ARMS), levels].to_numpy()
        metrics = score_vectors(duration)
        for metric, model in score_vectors(primary).items():
            diff, se = mean_se(model - metrics[metric], ns)
            half = norm.ppf(0.975) * se
            reports.append(
                {
                    "trial": trial,
                    "metric": metric,
                    "duration_loss": mean_se(metrics[metric], ns)[0],
                    "primary_loss": mean_se(model, ns)[0],
                    "primary_minus_duration": diff,
                    "lower": diff - half,
                    "upper": diff + half,
                }
            )
    write("duration_scores", reports)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze", "score"])
    if parser.parse_args().action == "freeze":
        freeze()
    else:
        score()
