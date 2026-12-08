"""Sensitivity analysis of the recorded executive-function subgroup and missing visits."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import t
from sources import HERE, table


def analyze(write):
    d = pd.read_csv(HERE / "participants.csv")
    d = d[d.arm.isin(["conventional", "adaptability"]) & d.tmt_complete.notna()].copy()
    rows = []
    for (status, arm), g in d.groupby(["tmt_complete", "arm"]):
        for visit in (1, 2, 3):
            obs = g[f"fac{visit}"]
            n = len(g)
            m = obs.count()
            success = (obs >= 4).sum()
            rows.append(
                (
                    int(status),
                    arm,
                    visit,
                    n,
                    m,
                    success,
                    n - m,
                    success / n,
                    success / m if m else np.nan,
                    g[f"poma{visit}"].mean(),
                    g.get(f"neadl{visit}", pd.Series(dtype=float)).mean(),
                )
            )
    measures = pd.DataFrame(
        rows,
        columns=[
            "tmt_completed",
            "arm",
            "visit",
            "randomized",
            "measured",
            "independent",
            "unknown",
            "documented_rate",
            "assessed_rate",
            "poma_mean",
            "neadl_mean",
        ],
    )
    table(measures, "executive_function.csv", write)
    output = []
    for visit, sub in measures.groupby("visit"):
        x = sub.set_index(["tmt_completed", "arm"])
        # Interaction = (adaptability - conventional) in noncompleters minus the same difference in completers.
        sign = np.array([1, -1, -1, 1])
        groups = x.loc[
            [
                (0, "adaptability"),
                (0, "conventional"),
                (1, "adaptability"),
                (1, "conventional"),
            ]
        ]
        p = groups.documented_rate.to_numpy()
        n = groups.randomized.to_numpy()
        unk = (groups.unknown / groups.randomized).to_numpy()
        base = sign @ p
        worst = base - np.sum(unk[sign < 0])
        best = base + np.sum(unk[sign > 0])
        pieces = p * (1 - p) / (n - 1)
        variance = pieces.sum()
        df = variance**2 / np.sum(pieces**2 / (n - 1)) if variance else np.nan
        margin = t.ppf(0.975, df) * np.sqrt(variance)
        output.append(
            (
                visit,
                base,
                base - margin,
                base + margin,
                sign @ groups.assessed_rate,
                sign @ (groups.measured / n),
                worst,
                best,
            )
        )
    table(
        pd.DataFrame(
            output,
            columns=[
                "visit",
                "documented_interaction",
                "welch_low",
                "welch_high",
                "assessed_interaction",
                "measurement_interaction",
                "unobserved_min_interaction",
                "unobserved_max_interaction",
            ],
        ),
        "executive_interactions.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    analyze(p.parse_args().write)
