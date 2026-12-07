"""Render the randomized arm contrasts and timing of subsequent operations."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator
from score import ROOT


def main():
    results = json.loads((ROOT / "results.json").read_text())
    data = json.loads((ROOT / "observations.json").read_text())
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(11.8, 4.7), gridspec_kw={"width_ratios": [1, 1]}
    )
    fig.subplots_adjust(left=0.18, right=0.98, bottom=0.23, top=0.78, wspace=0.75)
    fig.suptitle(
        "Further operations after a proximal humerus fracture",
        x=0.02,
        y=0.97,
        ha="left",
        fontsize=18,
        fontweight="bold",
    )
    teal = "#0a7177"
    orange = "#ab5424"
    a.set_title(
        "Plate fixation versus nonsurgical care", fontsize=12, loc="left", pad=12
    )
    pairs = [
        ("NITEP, two-part", "complex_to_two"),
        ("NITEP, three- or four-part", "two_to_complex"),
        ("Sweden, three-part", "complex_to_sweden_reported"),
    ]
    for i, (_, key) in enumerate(pairs):
        mid, lo, hi = np.array(results["transfers"][key]["observed_difference"]) * 100
        a.errorbar(
            mid, i, xerr=[[mid - lo], [hi - mid]], fmt="o", color=teal, lw=2, capsize=4
        )
    a.set_yticks(range(len(pairs)), [name for name, _ in pairs])
    a.axvline(0, c="#829197", ls="--", lw=1)
    a.set(
        xlim=(-9, 48),
        ylim=(2.55, -0.55),
        xlabel="Excess risk after plate fixation\n(percentage points, 95% interval)",
    )
    b.set_title("When did patients return to surgery?", fontsize=12, loc="left", pad=12)
    for arm, t, frontal, lateral in data["swedish_plate"]["revisions"]:
        if arm == "nonoperative":
            y = 0
            marker = "s"
            color = orange
        else:
            good = abs(frontal - 135) <= 20 and abs(lateral) <= 25
            y = 2 if good else 1
            marker = "o"
            color = teal
        b.scatter(t, y, s=45, marker=marker, color=color, zorder=3)
    b.axvline(12, ls="--", color="#829197", lw=1)
    b.axvline(24, ls=":", color="#829197", lw=1)
    b.set_yticks(
        [2, 1, 0],
        [
            "Plate, within\nangle criteria",
            "Plate, outside\nangle criteria",
            "Nonsurgical",
        ],
    )
    b.xaxis.set_major_locator(FixedLocator([0, 6, 12, 18, 24]))
    b.set(xlim=(-1, 26), ylim=(-0.55, 2.55), xlabel="Months after initial treatment")
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(length=0, pad=5)
        ax.grid(axis="x", alpha=0.12)
    fig.text(
        0.02,
        0.034,
        "Swedish trial as reported, including one procedure at 24.8 months. Each marker in the timing panel represents one person.",
        fontsize=9,
        color="#374751",
    )
    fig.savefig(ROOT / "further_surgery.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
