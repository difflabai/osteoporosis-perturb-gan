"""Show the two randomized outcomes in the risk groups fixed before scoring."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from source import HERE


def draw(path):
    effects = pd.read_csv(HERE / "cast_effects.csv").set_index(["metric", "cohort"])
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True, layout="constrained")
    for ax, metric, mult, title, unit in zip(
        axes,
        ["tilt_over10", "dash2"],
        [100, 1],
        ["Residual dorsal tilt >10° at 12 weeks", "Reported disability at 2 weeks"],
        ["Difference per 100 people", "Difference in DASH points"],
    ):
        for y, group, color in [
            (2, "higher", "#00776b"),
            (1, "lower", "#507da0"),
            (0, "older", "#555555"),
        ]:
            point, lo, hi = (
                effects.loc[(metric, group), ["difference", "low95", "high95"]] * mult
            )
            ax.plot([lo, hi], [y, y], color=color, lw=2)
            ax.scatter(point, y, color=color, s=45)
        ax.axvline(0, ls="--", lw=1, color="#777777")
        ax.spines[["right", "top", "left"]].set_visible(False)
        ax.set(
            ylim=(-0.5, 2.5),
            yticks=[0, 1, 2],
            yticklabels=[
                "All aged 65+",
                "Lower predicted risk",
                "Higher predicted risk",
            ],
            xlabel=unit,
        )
        ax.set_title(title, fontsize=12, loc="left")
        ticks = ax.get_xticks()
        ax.set_xticks(ticks[(ticks >= ax.get_xlim()[0]) & (ticks <= ax.get_xlim()[1])])
    fig.suptitle("Above-elbow minus below-elbow cast, with 95% intervals", fontsize=14)
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    draw(p.parse_args().output)
