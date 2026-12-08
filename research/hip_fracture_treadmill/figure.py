"""Show measured walking status and the uncertainty around the subgroup contrast."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter, PercentFormatter
from sources import HERE


def plot():
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(10, 4.5), gridspec_kw={"width_ratios": [1.12, 1]}
    )
    fig.subplots_adjust(left=0.17, right=0.97, top=0.75, bottom=0.22, wspace=0.52)
    arms = (
        pd.read_csv(HERE / "arm_outcomes.csv")
        .query("visit==2")
        .set_index("arm")
        .loc[["adaptability", "conventional", "usual"]]
    )
    colors = ["#237466", "#ac6d37", "#d4d9df"]
    for yi, (_, r) in enumerate(arms.iterrows()):
        counts = [
            int(r.independent),
            int(r.fac_measured - r.independent),
            int(r.randomized - r.fac_measured),
        ]
        start = 0.0
        for j, n in enumerate(counts):
            width = n / r.randomized
            a.barh(
                yi,
                width,
                left=start,
                color=colors[j],
                height=0.53,
                edgecolor="white",
                lw=0.7,
            )
            a.text(
                start + width / 2,
                yi,
                str(n),
                va="center",
                ha="center",
                fontsize=9,
                color="white" if j < 2 else "#202830",
            )
            start += width
    a.set_yticks(
        range(3), ["Projected targets", "Ordinary treadmill", "Usual physiotherapy"]
    )
    a.set(
        xlim=(0, 1),
        ylim=(2.55, -0.55),
        xticks=[0, 0.25, 0.5, 0.75, 1],
        xlabel="Share of randomized group",
    )
    a.xaxis.set_major_formatter(PercentFormatter(1))
    a.set_title(
        "Walking four weeks after training", loc="left", fontsize=11, weight="bold"
    )
    rows = (
        pd.read_csv(HERE / "walking_contrasts.csv")
        .query("comparator=='conventional'")
        .set_index("subgroup")
    )
    for i, n in enumerate(["all", "tmt_incomplete", "tmt_complete"]):
        r = rows.loc[n]
        b.plot([r.low, r.high], [i, i], color="#536170", lw=2)
        b.scatter(r.documented_rd, i, color="#1b534c", s=46, zorder=3)
    b.axvline(0, color="#adb3b9", lw=0.9, ls="--")
    b.set_yticks(range(3), ["All", "TMT-B\nincomplete", "TMT-B\ncomplete"])
    b.set(
        xlim=(-0.7, 0.7),
        ylim=(2.55, -0.55),
        xticks=[-0.6, -0.3, 0, 0.3, 0.6],
        xlabel="Documented independence (percentage points)\nProjected targets minus ordinary treadmill",
    )
    b.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{100 * x:.0f}"))
    b.set_title("Difference and 95% interval", loc="left", fontsize=11, weight="bold")
    for ax in (a, b):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.legend(
        handles=[
            Patch(facecolor=c, label=v)
            for c, v in zip(
                colors,
                [
                    "Independent on level ground",
                    "Needed help or supervision",
                    "Visit missing",
                ],
            )
        ],
        loc="upper center",
        bbox_to_anchor=(0.52, 0.95),
        ncol=3,
        frameon=False,
    )
    fig.text(
        0.5,
        0.06,
        "Numbers inside the bars count people. TMT-B is the baseline five-minute Trail Making Test B.",
        ha="center",
        fontsize=9,
    )
    fig.savefig(HERE / "walking_after_training.png", dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    plot()
