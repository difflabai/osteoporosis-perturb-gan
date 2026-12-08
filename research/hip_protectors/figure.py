"""Plot held-out coverage in 14 homes and external program-arm forecasts."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

from source import HERE


def plot(path):
    homes = pd.read_csv(HERE / "homes.csv")
    scores = pd.read_csv(HERE / "external_coverage.csv")
    primary = scores.query(
        "method=='particlegan' and variant=='primary' and "
        "seed=='both' and step==3000 and mass==.05"
    )
    arms = ["hamburg_offer", "hamburg_control"]
    data = primary.set_index("target").loc[arms]
    proxy = scores.query("method=='proxy'").set_index("target").loc[arms]
    blue, orange, ink = "#276180", "#bd542c", "#243640"
    fig, (left, right) = plt.subplots(
        1,
        2,
        figsize=(9.4, 4.0),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.15, 1]},
    )
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e1e6e8", linewidth=0.7)
        ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        ax.set_ylabel("Falls with protectors worn")
        ax.set_ylim(0, 1)
    left.set_title("14 British Columbia care homes", loc="left", weight="bold")
    left.plot([0, 1], [0, 1], linestyle=":", color="#829196")
    left.axhline(0.5, color="#829196", linewidth=1, linestyle="--")
    left.scatter(
        homes.ever_worn,
        homes.fall_coverage,
        c=[orange if c < 0.5 else blue for c in homes.fall_coverage],
        s=48,
        edgecolor="white",
        linewidth=0.8,
        zorder=3,
    )
    left.annotate(
        "Home 9",
        (0.6561, 0.4256),
        xytext=(0.695, 0.326),
        color=ink,
        arrowprops={"arrowstyle": "-", "color": ink},
    )
    left.set_xlabel("Fallers who wore protectors at least once")
    left.set_xlim(0.14, 0.89)
    left.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    right.set_title("Hamburg trial, pooled falls", loc="left", weight="bold")
    positions = [0, 1]
    for dx, vals, label, mark, color in [
        (-0.17, data.actual, "Recorded", "o", ink),
        (0, data.estimate, "ParticleGAN", "D", orange),
        (0.17, proxy.estimate, "Faller percentage", "^", blue),
    ]:
        right.scatter(
            [x + dx for x in positions],
            vals,
            label=label,
            color=color,
            marker=mark,
            s=62,
            zorder=3,
        )
        for x, value in zip(positions, vals):
            right.text(
                x + dx,
                value + (0.045 if dx >= 0 else -0.085),
                f"{value:.0%}",
                ha="center",
                fontsize=9,
                color=color,
            )
    right.set_xlim(-0.45, 1.45)
    right.set_xticks(positions, ["Staff training + pads", "Control"])
    right.legend(loc="upper left", frameon=False, fontsize=9, ncols=1)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    plot(parser.parse_args().output)
