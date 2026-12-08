"""Render outreach reach and the availability of treatment documentation."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from registry import HERE


def plot(path):
    outcomes = pd.read_csv(HERE / "bmd_capture.csv")
    subset = outcomes[outcomes.days.eq(180)].set_index(["rule", "bmd"])
    audit = pd.read_csv(HERE / "discharge.csv")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.2, 4), layout="constrained")
    labels = [
        "All 296 people",
        "ParticleGAN",
        "Logistic regression",
        "Oldest first",
        "BMD required, then age",
    ]
    rules = ["primary_3000", "primary_3000", "logistic", "age", "bmd_age"]
    left, right = [], []
    for i, rule in enumerate(rules):
        column = "cases" if i == 0 else "reached"
        left.append(subset.loc[(rule, 0), column])
        right.append(subset.loc[(rule, 1), column])
    pos = np.arange(len(labels))
    ax.barh(pos, left, color="#126e72", label="No recorded BMD")
    ax.barh(pos, right, left=left, color="#be722d", label="Recorded BMD")
    ax.set_yticks(pos, labels)
    ax.invert_yaxis()
    ax.set_xticks(range(5))
    ax.set_xlim(0, 4.15)
    ax.set_xlabel("People with a recorded repeat fracture")
    ax.set_title("Who would 72 early reviews reach?", loc="left", weight="bold")
    ax.legend(
        loc="upper left",
        bbox_to_anchor=(-0.02, -0.19),
        ncol=2,
        frameon=False,
        fontsize=8,
    )
    x = audit.year
    rate = 100 * audit.documented / audit.eligible
    bx.plot(x, rate, color="#37455f", lw=2, marker="o")
    for year, p, documented, eligible in zip(
        x, rate, audit.documented, audit.eligible, strict=True
    ):
        bx.annotate(
            f"{documented}/{eligible}",
            (year, p),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=8,
        )
    bx.set_title("What was recorded by discharge?", loc="left", weight="bold")
    bx.set_ylabel("Eligible hip discharges with a study drug (%)")
    bx.set_xticks(
        x, [str(year) if year != 2023 else "2023*" for year in x], rotation=25
    )
    bx.set_xlim(2016.6, 2023.4)
    bx.set_ylim(0, 82)
    bx.text(
        0, -0.25, "*The public file ends in August.", transform=bx.transAxes, fontsize=8
    )
    for axis in (ax, bx):
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(length=0)
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    plot(p.parse_args().output)
