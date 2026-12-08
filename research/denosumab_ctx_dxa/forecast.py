"""Forecast Swiss priority from CTX rank using only the Italian outcomes."""

import argparse
import hashlib

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from source import HERE, table


def predict(write):
    italy = pd.read_csv(HERE / "italy.csv")
    rows = []
    swiss = pd.read_csv(HERE / "swiss_inputs.csv")
    for cohort, g in [("visible", swiss), ("circles", swiss[swiss.marker == "circle"])]:
        rank = (rankdata(g.ctx_fraction_uln) - 0.5) / len(g)
        rows.extend(zip([cohort] * len(g), g.record, rank))
    # Keep a lookup for every possible single or tied midrank in 104 observations.
    # Index 1 is the lowest single rank. Even indices are possible block midranks.
    rows.extend(("roc_grid", i, i / 208) for i in range(1, 208))
    # Grid for coordinate uncertainty in the visible markers.
    n = len(swiss)
    rows.extend(("visible_grid", i, i / (2 * n)) for i in range(1, 2 * n))
    inputs = pd.DataFrame(rows, columns=["cohort", "record", "rank"])
    q = inputs["rank"].to_numpy()
    it_rank = (rankdata(italy.ctx_ng_l) - 0.5) / len(italy)
    coef = np.polyfit(it_rank, -italy.spine_change_percent, 1)

    def record(method, seed, updates, score):
        return inputs.assign(method=method, seed=seed, updates=updates, score=score)

    forecasts = [
        record("highest_ctx", "fixed", 0, q),
        record("linear", "fixed", 0, np.polyval(coef, q)),
        record("random", "fixed", 0, np.zeros_like(q)),
    ]
    for setting in ["primary", "challenger"]:
        pieces = []
        for seed in [22, 251]:
            with np.load(HERE / "weights" / f"{setting}-{seed}.npz") as state:
                assert (
                    str(state["input_sha256"])
                    == hashlib.sha256((HERE / "italy.csv").read_bytes()).hexdigest()
                )
                for step in [750, 1500, 3000]:
                    pairs = (
                        state[f"draws_{step}"].astype(float) * state["sd"]
                        + state["mean"]
                    )
                    ind = np.argsort(
                        abs(q[:, None] - pairs[:, 0]), axis=1, kind="stable"
                    )[:, :1024]
                    y = pairs[ind, 1]
                    pieces.extend(
                        [
                            record(setting, str(seed), step, -y.mean(axis=1)),
                            record(
                                setting + "_probability",
                                str(seed),
                                step,
                                (y <= -5).mean(axis=1),
                            ),
                        ]
                    )
        separate = pd.concat(pieces)
        ensemble = separate.groupby(
            ["cohort", "record", "rank", "method", "updates"], as_index=False
        ).score.mean()
        forecasts.extend([separate, ensemble.assign(seed="ensemble")])
    table(pd.concat(forecasts, ignore_index=True), "forecasts.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    predict(p.parse_args().write)
