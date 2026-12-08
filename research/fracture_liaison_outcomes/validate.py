"""Compare the locked predictions with whole people in the separate hospital."""

import argparse

import numpy as np
import pandas as pd

from cohort import ENDS, HERE, table


def score(write):
    held = pd.read_csv(HERE / "heldout.csv")
    source = pd.read_csv(HERE / "development.csv")
    assert set(held.record) == set(pd.read_csv(HERE / "reserved_records.csv").record)
    assert set(held.record).isdisjoint(source.record)
    forecasts = pd.read_csv(HERE / "forecasts.csv")
    methods = [c for c in forecasts if c not in ("baseline_score", "endpoint")]
    frames = []
    scores = []
    paired = []
    rng = np.random.default_rng(5717)
    for e in ENDS:
        d = held[["record", "baseline", e]].dropna().rename(columns={e: "observed"})
        lookup = forecasts[forecasts.endpoint == e].set_index("baseline_score")
        errors = {}
        for m in methods:
            f = d.baseline.map(lookup[m])
            assert np.isfinite(f).all()
            frames.append(d.assign(endpoint=e, method=m, predicted=f))
            err = (f - d.observed).to_numpy()
            errors[m] = np.abs(err)
            scores.append(
                (
                    e,
                    m,
                    len(d),
                    np.abs(err).mean(),
                    np.mean(err),
                    np.sqrt(np.mean(err**2)),
                )
            )
        best = min(
            [m for m in methods if m not in ("primary", "challenger")],
            key=lambda m: errors[m].mean(),
        )
        diff = errors["primary"] - errors[best]
        boot = rng.choice(diff, (10000, len(d)), replace=True).mean(axis=1)
        paired.append(
            (e, best, len(d), diff.mean(), *np.quantile(boot, [0.025, 0.975]))
        )
    table(pd.concat(frames, ignore_index=True), "individual_predictions.csv", write)
    table(
        pd.DataFrame(
            scores, columns=["endpoint", "method", "n", "mae", "bias", "rmse"]
        ),
        "scores.csv",
        write,
    )
    table(
        pd.DataFrame(
            paired,
            columns=["endpoint", "comparator", "n", "excess_mae", "lower", "upper"],
        ),
        "paired_errors.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    score(p.parse_args().write)
