"""Plot all identifiable formation/viability readings, highlighting coverage gaps."""

import argparse
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
INK = "#142d3b"
MUTED = "#4c6573"
LINE = "#cbdbdd"
GREEN = "#00766e"
AMBER = "#aa470f"


def figure():
    src = pd.read_csv(HERE / "responses.csv").dropna(subset=["mts0", "mts14"])
    absent = src[src.alp.isna()]
    recorded = src[src.alp.notna()].copy()
    assert len(src) == 82 and len(recorded) == 77
    assert absent.number.tolist() == [5, 14, 19, 35, 51]
    assert absent.low_mts.eq("yes").all()
    assert (recorded.low_mts == "yes").sum() == 8
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.edgecolor": LINE,
            "axes.axisbelow": True,
        }
    )
    fig = plt.figure(figsize=(13, 7.4), facecolor="white")
    text = fig.text
    text(
        0.05,
        0.936,
        "DIFFLAB   /   OSTEOPOROSIS     •     EXTERNAL SCREEN CHECK",
        size=10,
        color=GREEN,
        weight="bold",
    )
    text(
        0.05,
        0.855,
        "A formation marker can miss a low metabolic signal",
        size=23,
        weight="bold",
    )
    text(
        0.05,
        0.797,
        "Human stromal cells after a 24-hour pretreatment. Each percentage is relative to the untreated bar in its panel.",
        size=12,
        color=MUTED,
    )
    text(0.05, 0.707, "Five compounds lack an ALP bar", size=14, weight="bold")
    text(
        0.05,
        0.655,
        "All five were below 70% by MTS at least once.",
        size=10.5,
        color=MUTED,
    )
    for x, z in [(0.05, "Compound"), (0.346, "Day 0"), (0.434, "Day 14")]:
        text(
            x,
            0.578,
            z,
            ha="left" if x < 0.3 else "right",
            size=10,
            weight="bold",
            color=MUTED,
        )
    for i, r in enumerate(absent.itertuples()):
        y = 0.514 - 0.067 * i
        text(0.05, y, r.name.replace(" (hydrochloride hydrate)", ""), size=10.7)
        for x, value in [(0.346, r.mts0), (0.434, r.mts14)]:
            text(
                x,
                y,
                f"{value:.0%}",
                ha="right",
                size=11.1,
                weight="bold" if value < 0.7 else "normal",
                color=AMBER if value < 0.7 else INK,
            )
        fig.add_artist(
            plt.Line2D([0.05, 0.434], [y + 0.046, y + 0.046], lw=0.7, color=LINE)
        )
    text(
        0.05,
        0.16,
        "The figures do not explain the missing values.",
        size=10.4,
        color=MUTED,
    )
    text(0.52, 0.707, "77 compounds have both measurements", size=14, weight="bold")
    text(
        0.52,
        0.655,
        "Eight had low MTS at either time. All eight had ALP above 100%.",
        size=10.5,
        color=MUTED,
    )
    ax = fig.add_axes([0.565, 0.232, 0.382, 0.36])
    ax.grid(axis="y", color=LINE, lw=0.55)
    ax.axhspan(0, 70, color="#fdf1e7")
    ax.axhline(70, color=AMBER, lw=1, ls="--")
    ax.axvline(100, color=MUTED, lw=1, ls=":")
    for low, color, marker in [(False, GREEN, "o"), (True, AMBER, "D")]:
        keep = recorded[recorded.low_mts.eq("yes") == low]
        ax.scatter(
            keep.alp * 100,
            keep.mts14 * 100,
            color=color,
            marker=marker,
            s=36,
            edgecolors="white",
            lw=0.65,
            zorder=3,
            alpha=0.91,
        )
    r = recorded.set_index("number").loc[53]
    ax.annotate(
        "CAY10603   119%, 66%",
        (100 * r.alp, 100 * r.mts14),
        xytext=(181, 14),
        arrowprops={"arrowstyle": "-", "color": AMBER, "lw": 1.3},
        weight="bold",
        color=AMBER,
        fontsize=10,
    )
    ax.set(
        xlim=(0, 380),
        ylim=(0, 145),
        xticks=[0, 100, 200, 300],
        yticks=[0, 35, 70, 100, 140],
    )
    ax.set_xlabel("Day 14 ALP per DNA  (%)", fontsize=10.6)
    ax.set_ylabel("Day 14 MTS  (%)", fontsize=10.6)
    fig.add_artist(plt.Line2D([0.05, 0.953], [0.12, 0.12], lw=1, color=LINE))
    text(
        0.05,
        0.078,
        "Approximate readings from Dhaliwal et al. (2018), Supplementary Figures 1–3   •   doi.org/10.1038/s41598-018-34511-7",
        size=9.6,
    )
    text(
        0.05,
        0.04,
        "Diamonds mark MTS below 70% at either time. One day-zero point is borderline. MTS cannot distinguish fewer cells from lower activity per cell.",
        size=9.1,
        color=MUTED,
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=146)
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = HERE / "formation.png"
    data = figure()
    if args.write:
        path.write_bytes(data)
    else:
        np.testing.assert_array_equal(
            np.asarray(Image.open(io.BytesIO(data))), np.asarray(Image.open(path))
        )
