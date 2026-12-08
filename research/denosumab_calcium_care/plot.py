"""Plot the frozen stage forecasts against measured external event risks."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from data import HERE
from evaluate import GROUPS, interval


def plot(out):
    held = pd.read_csv(HERE / "held_risks.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.9), sharey=True)
    for ax, (outcome, title) in zip(
        axes,
        [("any", "Calcium below 8.5 mg/dL"), ("severe", "Calcium below 7.0 mg/dL")],
        strict=True,
    ):
        group = held[held.outcome.eq(outcome)]
        obs = group[group.method.eq("primary_3000")].set_index("stage").loc[GROUPS]
        y = np.arange(len(obs))
        p = obs.observed.to_numpy()
        bounds = np.array(
            [interval(k, n) for k, n in zip(obs.cases, obs.n, strict=True)]
        )
        ax.errorbar(
            100 * p,
            y + 0.17,
            xerr=100 * np.abs(bounds.T - p),
            fmt="o",
            color="#165c62",
            lw=1.6,
            capsize=3,
            label="Taiwan observed (95% interval)",
        )
        ax.scatter(100 * obs.risk, y, marker="D", color="#b34f21", label="ParticleGAN")
        shrunk = group[group.method.eq("shrink_20")].set_index("stage").loc[GROUPS]
        ax.scatter(
            100 * shrunk.risk,
            y - 0.17,
            marker="|",
            s=115,
            color="#465885",
            label="Japanese stage rates with shrinkage",
        )
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
        ax.set_xlim((-1, 56) if outcome == "any" else (-0.4, 15))
        ax.set_xlabel("People per 100")
        ax.grid(axis="x", alpha=0.22)
        ax.spines[["left", "right", "top"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(
        range(3),
        ["eGFR ≥30\n(n = 2,957)", "Stages 4–5\n(n = 150)", "Dialysis\n(n = 101)"],
    )
    axes[0].set_ylim(2.55, -0.55)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="lower center",
        ncol=3,
        frameon=False,
        fontsize=9,
        columnspacing=1,
        handletextpad=0.45,
    )
    fig.subplots_adjust(left=0.13, right=0.97, top=0.91, bottom=0.23, wspace=0.13)
    fig.savefig(out, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, nargs="?", default=HERE / "calcium.png")
    plot(p.parse_args().output)
