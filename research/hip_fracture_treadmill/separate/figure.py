"""Plot how participants' treatment advantages and the evaluated walking policy differ."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent


def figure():
    offers = pd.read_csv(HERE / "offer_comparison.csv").sort_values(
        "separate_advantage"
    )
    cols = ["#195b61", "#a44e24"]
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(10.7, 4), gridspec_kw={"width_ratios": [1.15, 1]}
    )
    x = np.arange(1, len(offers) + 1)
    for key, label, color in zip(
        ["shared_advantage", "separate_advantage"],
        ["Shared network", "Separate arm models"],
        cols,
    ):
        a.scatter(x, offers[key], s=17, c=color, label=label)
    a.axhline(0.10, ls="--", color="#3a444b", lw=1, label="Offer threshold")
    a.set_xlabel("Participants ordered by separate-model estimate")
    a.set_ylabel("Predicted gain over ordinary treadmill")
    a.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    a.set_title(
        "Who would receive projected targets?", loc="left", fontsize=11, weight="bold"
    )
    a.legend(loc="upper left", frameon=False, fontsize=8)
    rows = []
    for folder in [HERE.parent, HERE]:
        df = pd.read_csv(folder / "policy_values.csv")
        rows.append(
            df.query("method=='primary' and updates==3000 and threshold==0.1").iloc[0]
        )
    for j, (arm, label) in enumerate(
        [("conventional", "Ordinary for all"), ("adaptability", "Targets for all")]
    ):
        for i, (r, color) in enumerate(zip(rows, cols)):
            v = r["rd_vs_" + arm]
            lo = r["low_vs_" + arm]
            hi = r["high_vs_" + arm]
            y = j + (i - 0.5) * 0.22
            b.hlines(y, lo, hi, color=color, lw=1.8)
            b.scatter(v, y, s=40, color=color, zorder=3)
    b.axvline(0, color="#68737c", lw=0.9)
    b.set_yticks([0, 1], ["Ordinary for all", "Targets for all"])
    b.set_ylim(1.5, -0.5)
    b.set_title(
        "Did the rule improve documented walking?",
        loc="left",
        fontsize=11,
        weight="bold",
    )
    b.set_xlabel("Difference vs fixed program (95% interval)")
    b.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    for ax in [a, b]:
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(alpha=0.13)
        ax.set_axisbelow(True)
    fig.subplots_adjust(left=0.085, right=0.98, bottom=0.18, top=0.85, wspace=0.50)
    fig.savefig(HERE / "walking_offers.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    figure()
