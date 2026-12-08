"""Display observed pain grades and comparative value of the held offer rule."""

import argparse
from io import BytesIO

import matplotlib
import numpy as np
import pandas as pd
from cohort import HERE

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def figure(write):
    counts = pd.read_csv(HERE / "source_grades.csv").set_index(["source", "arm"])
    g = counts.loc[[("participant_file", 2), ("participant_file", 1), ("figure_3", 1)]]
    c = pd.read_csv(HERE / "comparisons.csv").query("policy=='primary_3000_half'")
    fig, (left, right) = plt.subplots(
        1,
        2,
        figsize=(10, 3.5),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.1, 1]},
    )
    y = np.arange(3)
    start = np.zeros(3)
    labels = ["Painless", "Mild", "Severe, assisted", "Rescue needed"]
    colors = ["#17687e", "#8cc4c9", "#d79675", "#923f28"]
    for i, (color, label) in enumerate(zip(colors, labels, strict=True), 1):
        count = g[f"grade{i}"].to_numpy()
        left.barh(y, count, left=start, color=color, label=label)
        for j, (x, n) in enumerate(zip(start, count, strict=True)):
            if n:
                left.text(
                    x + n / 2,
                    j,
                    str(n),
                    ha="center",
                    va="center",
                    color="white" if i in (1, 4) else "#212121",
                )
        start += count
    left.set(
        yticks=y,
        yticklabels=[
            "PENG · both sources",
            "Control · patient file",
            "Control · Figure 3",
        ],
        xlabel="People per randomized group",
        xlim=(0, 30),
    )
    left.invert_yaxis()
    left.legend(
        ncol=2,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.21),
        fontsize=8,
        frameon=False,
    )
    left.set_title("Pain while sitting for anesthesia", loc="left", fontsize=12)
    labels = ["Random allocation", "Higher baseline pain", "Logistic regression"]
    for j, row in enumerate(c.itertuples()):
        right.plot([100 * row.low, 100 * row.high], [j, j], color="#28596a", lw=2)
        right.scatter(100 * row.difference, j, color="#28596a", zorder=2)
    right.axvline(0, color="#777", ls="--", lw=1)
    right.set(
        yticks=np.arange(3),
        yticklabels=labels,
        xlabel="Difference in success (percentage points)",
        ylim=(2.55, -0.55),
    )
    right.set_title(
        "ParticleGAN versus other rules\n15 blocks for 30 held patients",
        loc="left",
        fontsize=12,
    )
    for ax in (left, right):
        ax.spines[["right", "top"]].set_visible(False)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    path = HERE / "positioning_pain.png"
    if write:
        path.write_bytes(buf.getvalue())
    elif buf.getvalue() != path.read_bytes():
        raise AssertionError(path)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    figure(p.parse_args().write)
