"""Plot the difference between a cortical bridge and the trial's full union definition."""

import matplotlib.pyplot as plt
import numpy as np
from study import ROOT, load


def figure():
    data = load("outcomes.json")
    fig, axes = plt.subplots(
        1, 2, figsize=(9.5, 4.0), sharey=True, layout="constrained"
    )
    for ax, arm, title in zip(
        axes, ["placebo", "alendronate"], ["Placebo", "Early alendronate"], strict=True
    ):
        visits = [data["visits"][str(w)][arm] for w in [2, 4, 6, 8]]
        x = np.arange(4)
        for off, color, kind in [
            (-0.18, "#7589ac", "Cortical bridge"),
            (0.18, "#14634f", "Full union"),
        ]:
            if kind == "Full union":
                heights = [100 * v["union"] / v["assessed"] for v in visits]
            else:
                heights = [
                    100 * sum(v["cortices"][3:]) / sum(v["cortices"]) for v in visits
                ]
            bars = ax.bar(x + off, heights, 0.34, label=kind, color=color, zorder=2)
            ax.bar_label(bars, fmt="%.0f%%", padding=2, fontsize=8)
        ax.set(
            title=title,
            xlabel="Scheduled follow-up (weeks)",
            xticks=x,
            xticklabels=[2, 4, 6, 8],
            ylim=(0, 100),
        )
        ax.grid(axis="y", color="#d7d7d7", linewidth=0.7, zorder=-2)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Assessed participants (%)")
    axes[0].legend(frameon=False, loc="upper left")
    fig.savefig(ROOT / "union.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    figure()
