"""Plot randomized functional effects and held-person forecast errors."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from cohort import HERE


def plot(path):
    visits = pd.read_csv(HERE / "visits.csv")
    effects = pd.read_csv(HERE / "randomized_outcomes.csv").query("measure=='hhs'")
    pred = pd.read_csv(HERE / "forecasts.csv")
    held = visits.query("week == 12 and held").set_index("subject")
    fig, (l, r) = plt.subplots(
        1,
        2,
        figsize=(10.9, 4.6),
        layout="constrained",
        gridspec_kw={"width_ratios": [1, 1.12]},
    )
    y = np.arange(len(effects))[::-1]
    l.axvline(0, color="#686868", lw=1)
    l.axvline(
        8, color="#936920", lw=1.3, linestyle="--", label="8-point decision margin"
    )
    l.errorbar(
        effects.difference,
        y,
        xerr=[
            effects.difference - effects.lower95,
            effects.upper95 - effects.difference,
        ],
        fmt="o",
        capsize=4,
        color="#196c7c",
        lw=2,
    )
    l.set(
        yticks=y,
        yticklabels=[f"Week {h}" for h in effects.week],
        xlabel="Hip-score difference (teriparatide − placebo)",
        ylim=(-1.0, 4.7),
        xlim=(-16, 14),
    )
    l.set_title("Function after fracture fixation", loc="left")
    l.legend(loc="lower left", frameon=False, fontsize=9)
    r.plot([25, 100], [25, 100], color="#a6a6a6", lw=1)
    for method, label, marker, c in [
        ("mean", "Training-arm mean", "o", "#b24c26"),
        ("primary_3000", "ParticleGAN", "x", "#166583"),
    ]:
        s = pred[pred.method == method].set_index("subject").loc[held.index]
        factual = np.where(held.arm.eq("placebo"), s.placebo, s.teriparatide)
        r.scatter(held.hhs, factual, label=label, marker=marker, c=c, s=36, alpha=0.9)
    r.set(
        xlabel="Observed week-12 hip score",
        ylabel="Predicted score for assigned treatment",
        xlim=(24, 101),
        ylim=(24, 101),
    )
    r.set_title("Predictions for 20 held-out patients", loc="left")
    r.legend(loc="upper left", frameon=False, fontsize=9)
    for ax in [l, r]:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.16)
    fig.suptitle(
        "How much did teriparatide change hip function?",
        x=0.015,
        ha="left",
        fontsize=16,
    )
    fig.supxlabel(
        "Harris Hip Score ranges from 0 to 100. Higher is better. Bars are 95% Welch intervals.\n"
        "Randomized arms had 25 patients each through week 12. At week 24, 22 placebo patients survived and were scored.",
        fontsize=9,
    )
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    plot(a.output)
