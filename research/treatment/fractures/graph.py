"""Visualize held-drug error and the effect of refitting the regressions."""

import argparse
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from PIL import Image

HERE = Path(__file__).resolve().parent


def make():
    f = (
        pd.read_csv(HERE / "clinical_evaluation.csv")
        .query("design=='primary'")
        .pivot(index="endpoint", columns="model", values="mae")
    )
    d = (
        pd.read_csv(HERE / "clinical_paired.csv")
        .query("comparator=='training_mean'")
        .set_index("endpoint")
    )
    e = pd.read_csv(HERE / "enumerated.csv").set_index("endpoint")
    order = {
        "vertebral": "Vertebral",
        "all": "All fractures",
        "hip": "Hip",
        "nonvertebral": "Nonvertebral",
    }
    ink = "#122C3A"
    teal = "#006F65"
    slate = "#475972"
    grey = "#566B78"
    bg = "#FBFCFA"
    fig = plt.figure(figsize=(12.5, 6.9), facecolor=bg)

    def note(x, y, s, size=12, c=ink, bold=False, align="left"):
        fig.text(
            x,
            y,
            s,
            fontsize=size,
            color=c,
            fontweight="bold" if bold else "normal",
            va="center",
            ha=align,
        )

    note(
        0.04,
        0.938,
        "OSTEOPOROSIS     /     16 TRIALS     /     11 DRUGS HELD OUT ONE AT A TIME",
        11,
        teal,
        True,
    )
    note(
        0.04,
        0.854,
        "How well does hip density predict fracture effects?",
        23,
        ink,
        True,
    )
    note(
        0.04,
        0.78,
        "A larger treatment effect on hip density helped most with vertebral fractures. The uncertainty depends on refitting.",
        12.7,
        grey,
    )
    note(0.04, 0.67, "Mean absolute error", 14, ink, True)
    note(0.04, 0.605, "Smaller is better", 11, grey)
    note(0.273, 0.605, "Mean", 11, grey, True, "center")
    note(0.399, 0.605, "Hip density", 11, teal, True, "center")
    note(0.523, 0.67, "Difference from the mean predictor", 14, ink, True)
    note(0.523, 0.605, "Fixed forecasts", 11, slate, True)
    note(0.72, 0.605, "Refit in every resample", 11, teal, True)
    ax = fig.add_axes([0.515, 0.282, 0.436, 0.287], facecolor=bg)
    ax.axvline(0, ls="--", color="#71808B", lw=1.2)
    for i, (ep, title) in enumerate(order.items()):
        y = 3 - i
        cy = 0.282 + 0.287 * (y + 0.5) / 4
        note(0.04, cy, title, 13, ink, i == 0)
        note(0.273, cy, f"{f.loc[ep, 'training_mean']:.3f}", 13, grey, False, "center")
        note(0.399, cy, f"{f.loc[ep, 'hip_change']:.3f}", 13, teal, True, "center")
        for off, c, l, h in [
            (+0.115, slate, d.loc[ep, "lo"], d.loc[ep, "hi"]),
            (-0.115, teal, e.loc[ep, "lower"], e.loc[ep, "upper"]),
        ]:
            ax.plot(
                [l, h], [y + off, y + off], c=c, linewidth=2.3, solid_capstyle="round"
            )
            ax.scatter(
                d.loc[ep, "difference"],
                y + off,
                s=59,
                c=c,
                edgecolors="white",
                zorder=3,
            )
    ax.set(
        xlim=(-0.345, 0.105),
        ylim=(-0.5, 3.5),
        xticks=[-0.3, -0.2, -0.1, 0, 0.1],
        yticks=[],
    )
    ax.spines[:].set_visible(False)
    ax.tick_params(axis="x", labelsize=10, pad=1, colors=grey, length=0)
    note(
        0.04,
        0.229,
        "Error uses the natural log of each trial’s fracture ratio.",
        10,
        grey,
    )
    note(
        0.523,
        0.208,
        "Values left of zero favor hip density. Lines show 95% intervals.",
        10,
        grey,
    )
    note(
        0.04,
        0.136,
        "When the models were refit, all four intervals included zero. The vertebral interval ended at +0.00013.",
        12.5,
        ink,
        True,
    )
    note(
        0.04,
        0.069,
        "DiffLab   /   Secondary analysis of FNIH–ASBMR SABRE, doi.org/10.1002/jbmr.4433   /   Trial comparisons only. A scan cannot establish individual benefit.",
        9.4,
        grey,
    )
    buf = BytesIO()
    fig.savefig(buf, dpi=160, format="png")
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    file = HERE / "trials.png"
    data = make()
    if p.parse_args().write:
        file.write_bytes(data)
    else:
        np.testing.assert_array_equal(
            np.asarray(Image.open(file)), np.asarray(Image.open(BytesIO(data)))
        )
