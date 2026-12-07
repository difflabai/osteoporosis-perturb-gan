"""Plot the trial-specific aspirin minus heparin differences in percentage points."""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent


def point(ax, y, mean, lo, hi, color):
    ax.plot([lo, hi], [y, y], color=color, lw=2, zorder=2)
    ax.plot([lo, hi], [y, y], "|", color=color, ms=8)
    ax.scatter(mean, y, color=color, s=29, zorder=3)


def plot():
    with (ROOT / "fracture_figures.csv").open() as f:
        rows = list(csv.DictReader(f))
    result = json.loads((ROOT / "results.json").read_text())
    fig, (lt, rt) = plt.subplots(
        1, 2, figsize=(11, 4.5), gridspec_kw={"width_ratios": [1.25, 1]}
    )
    fig.subplots_adjust(left=0.19, right=0.96, bottom=0.22, top=0.74, wspace=0.40)
    ink, teal, clay = "#253b4a", "#17695d", "#a34c24"
    fig.suptitle(
        "Aspirin versus injected heparin after a femur fracture",
        x=0.04,
        y=0.96,
        ha="left",
        fontsize=17,
        weight="bold",
        color=ink,
    )
    lt.set_title("Older femur-fracture subgroup", loc="left", fontsize=13)
    rt.set_title("Femoral-neck arthroplasty trial", loc="left", fontsize=13)
    for i, r in enumerate(rows):
        point(
            lt,
            4 - i,
            *[float(r[k]) for k in ("difference_pct", "lower_pct", "upper_pct")],
            teal,
        )
    lt.set(
        ylim=(-0.65, 4.8),
        xlim=(-10, 6),
        xticks=[-10, -5, 0, 5],
        yticks=list(range(4, -1, -1)),
        yticklabels=[
            "Death",
            "Pulmonary embolism",
            "Proximal DVT",
            "Distal DVT",
            "Bleeding",
        ],
    )
    d = result["neck_pairwise"]["any_dvt"]
    lo, hi = d["newcombe_95_pp"]
    mid = d["aspirin_minus_lmwh_pp"]
    point(rt, 1, mid, lo, hi, teal)
    rt.text(mid, 1.24, f"+{mid:.1f} points", ha="center", color=teal)
    rt.text(
        (lo + hi) / 2, 0.75, f"95% CI {lo:.1f} to +{hi:.1f}", ha="center", fontsize=9
    )
    rt.axvline(5, ls="--", color=clay, linewidth=1)
    rt.text(5.4, 1.57, "Study margin +5", color=clay, fontsize=9)
    rt.set(xlim=(-9, 20), ylim=(0.35, 1.8), xticks=[-5, 0, 5, 10, 15, 20], yticks=[])
    for ax in (lt, rt):
        ax.axvline(0, color="#a5adb2", ls=":", lw=1, zorder=0)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#a5adb2")
        ax.tick_params(length=0, pad=6, labelsize=10)
        ax.set_xlabel(
            "Aspirin minus heparin (percentage points)", fontsize=10, labelpad=8
        )
    fig.text(
        0.04,
        0.067,
        "Left panel shows 90-day estimates and 95% intervals in 731 adults over 65. Right panel shows 12-week ultrasound-detected DVT in 108 adults.",
        fontsize=8.5,
        color=ink,
    )
    fig.text(
        0.04,
        0.025,
        "Positive values indicate more events with aspirin. DVT means deep vein thrombosis.",
        fontsize=8.5,
        color=ink,
    )
    fig.savefig(ROOT / "outcomes.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    plot()
