"""Evaluate window forecasts against the held-out plotted events."""

import argparse

import numpy as np
import pandas as pd

from events import HERE, table
from forecast import bins


def selected(idxs):
    if idxs == "none":
        return []
    return [int(s) - 1 for s in idxs.split("-")]


def score(write):
    source = pd.read_csv(HERE / "source_events.csv")
    target = pd.read_csv(HERE / "target_events.csv")
    all_events = pd.concat([source, target])
    counts = (
        all_events.groupby(["arm", "status", "trigger"])
        .size()
        .reset_index(name="events")
    )
    table(counts, "figure_counts.csv", write)
    probs = pd.read_csv(HERE / "window_probabilities.csv")
    plans = pd.read_csv(HERE / "frozen_windows.csv")
    decisions = []
    scores = []
    for arm, block in target[target.status == "repeat"].groupby("arm"):
        square = block.trigger.to_numpy() == "density"
        for r in plans.itertuples():
            windows = bins(block.month_from_baseline, r.offset)
            hits = (
                r.budget * square.sum() / 5
                if r.chosen == "random"
                else np.isin(windows[square], selected(r.chosen)).sum()
            )
            variations = [
                np.isin(windows[square], selected(p)).sum()
                for p in r.tied_optima.split(";")
            ]
            decisions.append(
                (
                    arm,
                    r.method,
                    r.seed,
                    r.updates,
                    r.offset,
                    r.budget,
                    r.chosen,
                    int(square.sum()),
                    hits,
                    int(square.sum()) - hits,
                    len(block),
                    len(block) - square.sum() + hits,
                    min(variations),
                    max(variations),
                )
            )
        for r in probs[probs.trigger.isin(["any", "density"])].itertuples():
            ts = block if r.trigger == "any" else block[block.trigger == "density"]
            window = bins(ts.month_from_baseline, r.offset)
            p = np.array([r.w1, r.w2, r.w3, r.w4, r.w5])
            brier = (np.eye(5)[window] - p) ** 2
            scores.append(
                (
                    arm,
                    r.method,
                    r.seed,
                    r.updates,
                    r.offset,
                    r.trigger,
                    len(ts),
                    brier.sum(1).mean() if len(ts) else np.nan,
                )
            )
    table(
        pd.DataFrame(
            decisions,
            columns=[
                "arm",
                "method",
                "seed",
                "updates",
                "offset",
                "budget",
                "chosen",
                "density_only_repeats",
                "density_only_captured",
                "density_only_missed",
                "all_repeats",
                "all_captured",
                "min_hit_over_ties",
                "max_hit_over_ties",
            ],
        ),
        "decisions.csv",
        write,
    )
    table(
        pd.DataFrame(
            scores,
            columns=[
                "arm",
                "method",
                "seed",
                "updates",
                "offset",
                "trigger",
                "events",
                "brier",
            ],
        ),
        "brier.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    score(p.parse_args().write)
