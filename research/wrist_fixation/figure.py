"""Show every available randomized hand score in the reserved group."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cohort import ARMS, HERE, cohort
from evaluate import EARLY, LATE

COLORS = ["#116c71", "#af5937", "#536799"]
LABELS = ["Volar plate", "External fixation", "Pinning"]


def figure(cache):
    data = cohort(cache, "reserved", [EARLY, LATE])
    fig, axes = plt.subplots(
        1, 2, figsize=(8.4, 4.0), sharey=True, layout="constrained"
    )
    for ax, variable, title in zip(axes, (EARLY, LATE), ("Six weeks", "Twelve months")):
        for i, arm in enumerate(ARMS):
            group = data.loc[data.arm == arm, variable].dropna().to_numpy()
            rng = np.random.default_rng(223 + i)
            ax.scatter(
                i + rng.uniform(-0.18, 0.18, len(group)),
                group,
                color=COLORS[i],
                s=20,
                alpha=0.50,
                linewidths=0,
            )
            ax.plot(
                [i - 0.23, i + 0.23], [group.mean()] * 2, color=COLORS[i], linewidth=3
            )
            ax.text(
                i, -5, f"n = {len(group)}", ha="center", fontsize=9, color="#454c52"
            )
        ax.set_xticks(range(3), LABELS, fontsize=9)
        ax.set_xlim(-0.5, 2.5)
        ax.set_ylim(-9, 104)
        ax.set_title(title, loc="left", fontsize=13)
        ax.grid(axis="y", color="#d2d6d8", linewidth=0.7)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "bottom"]].set_visible(False)
        ax.tick_params(length=0)
    axes[0].set_ylabel("Michigan Hand Outcomes Questionnaire (0–100)")
    fig.suptitle(
        "Hand recovery by assigned wrist fracture procedure",
        x=0.01,
        ha="left",
        fontsize=15,
        fontweight="bold",
    )
    fig.savefig(HERE / "hand_recovery.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    figure(p.parse_args().cache)
