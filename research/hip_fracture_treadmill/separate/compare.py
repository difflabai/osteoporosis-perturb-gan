"""Compare offer stability and factual risk prediction between the two network designs."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sources import HERE, table


def compare(write):
    df = pd.read_csv(HERE / "participants.csv").set_index("person")
    seeds = pd.read_csv(HERE / "separate/seed_forecasts.csv")
    offers = []
    scores = []
    for (model, step, seed), g in seeds.groupby(["method", "updates", "seed"]):
        p = g.pivot(index="person", columns="option", values="probability").loc[
            df.index
        ]
        delta = p.adaptability - p.conventional
        offer = delta >= 0.10
        actual = np.array([p.loc[i, arm] for i, arm in df.arm.items()])
        scores.append(
            {
                "setting": model,
                "updates": step,
                "seed": seed,
                "n": len(p),
                "offered": int(offer.sum()),
                "brier": ((df.documented - actual) ** 2).mean(),
                "minimum_advantage": delta.min(),
                "maximum_advantage": delta.max(),
            }
        )
        offers.extend(
            (idx, model, step, seed, bool(offer.loc[idx]), delta.loc[idx])
            for idx in p.index
        )
    table(pd.DataFrame(scores), "separate/seed_scores.csv", write)
    detailed = pd.DataFrame(
        offers, columns=["person", "setting", "updates", "seed", "offer", "advantage"]
    )
    latest = detailed.query("setting=='primary' and updates==3000").pivot(
        index="person", columns="seed", values="offer"
    )
    modes = []
    for layout, folder in [("shared", HERE), ("separate", HERE / "separate")]:
        p = (
            pd.read_csv(folder / "forecasts.csv")
            .query("method=='primary' and updates==3000")
            .pivot(index="person", columns="option", values="probability")
        )
        modes.append((p.adaptability - p.conventional).rename(layout + "_advantage"))
    values = pd.concat(modes, axis=1)
    values["offer_seed22"] = latest[22]
    values["offer_seed251"] = latest[251]
    values["offer_ensemble"] = values.separate_advantage >= 0.10
    table(values.reset_index(), "separate/offer_comparison.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    compare(p.parse_args().write)
