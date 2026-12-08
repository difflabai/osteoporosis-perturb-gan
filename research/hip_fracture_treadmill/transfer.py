"""Check observed obstacle negotiation, ordinary mobility and diary influence."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import t
from sources import HERE, table


def compare(write):
    d = pd.read_csv(HERE / "participants.csv")
    rows = []
    for visit in [1, 2, 3]:
        for outcome in [
            "obstacle_success",
            "obstacle_speed",
            "cognitive_speed",
            "ordinary_speed",
            "subtractions_walking",
            "poma",
            "neadl",
        ]:
            col = f"{outcome}{visit}"
            if col not in d:
                continue
            a = d.loc[d.arm == "adaptability", col].dropna()
            for other in ["conventional", "usual"]:
                b = d.loc[d.arm == other, col].dropna()
                var = np.array([a.var() / len(a), b.var() / len(b)])
                degrees = var.sum() ** 2 / np.sum(
                    var**2 / (np.array([len(a), len(b)]) - 1)
                )
                margin = t.ppf(0.975, degrees) * np.sqrt(var.sum())
                rd = a.mean() - b.mean()
                rows.append(
                    (
                        visit,
                        outcome,
                        other,
                        len(a),
                        len(b),
                        a.mean(),
                        b.mean(),
                        rd,
                        rd - margin,
                        rd + margin,
                    )
                )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "visit",
                "outcome",
                "comparator",
                "adaptability_n",
                "other_n",
                "adaptability_mean",
                "other_mean",
                "difference",
                "low",
                "high",
            ],
        ),
        "task_outcomes.csv",
        write,
    )
    g = d[
        d.arm.isin(["adaptability", "conventional"]) & d.years.gt(0) & d.falls.notna()
    ]
    influence = []
    for person in g.person:
        z = g[g.person != person].groupby("arm")[["falls", "years"]].sum()
        r = z.falls / z.years
        influence.append((person, r.adaptability / r.conventional))
    table(
        pd.DataFrame(
            influence, columns=["omitted", "adaptability_to_conventional_rate_ratio"]
        ),
        "fall_influence.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    compare(p.parse_args().write)
