"""Plot held-out hip-fracture capture and the observed cost of requiring a walk."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from cohort_data import HERE


def draw(write):
    french = (
        pd.read_csv(HERE / "review_yields.csv")
        .query("cohort=='French_evaluation' and slots==634")
        .set_index("method")
    )
    us = pd.read_csv(HERE / "access_yields.csv").query("slots==130").set_index("method")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.9), layout="constrained")
    cols = ["#286f68", "#d29c53", "#c9cfd1"]
    f = french.loc[["points", "density_primary_3000", "hip_primary_3000"]]
    u = us.loc[["requires_walk", "optional_gait", "age_bmi"]]
    panels = [
        (
            axes[0],
            [
                "Age, BMI and speed\npoint score",
                "ParticleGAN trained\non density",
                "ParticleGAN trained\non hip fractures",
            ],
            [f.hip_low_found, f.hip_higher_found, f.hip_total - f.hip_found],
            [
                "In early queue, low density",
                "In early queue, higher density",
                "Outside early queue",
            ],
            "Which hip fractures fell in the early queue?",
            "Women who later fractured their hip (98 total)",
        ),
        (
            axes[1],
            ["Requires timed walk", "Uses walk if available", "Age and BMI"],
            [u.found, u.slots - u.selected_unknown - u.found, u.selected_unknown],
            ["Confirmed low density", "Measured above cutoff", "Scan outcome unknown"],
            "Who filled the 130 US appointments?",
            "Early scan appointments",
        ),
    ]
    for ax, labels, data, keys, title, x_label in panels:
        left = np.zeros(3)
        for values, label, color in zip(data, keys, cols, strict=True):
            a = values.to_numpy()
            ax.barh([2, 1, 0], a, left=left, height=0.52, color=color, label=label)
            for i, num in enumerate(a):
                if num >= 2:
                    ax.text(
                        left[i] + num / 2,
                        2 - i,
                        f"{num:.1f}".removesuffix(".0"),
                        ha="center",
                        va="center",
                        fontsize=7,
                        color="white" if color == cols[0] else "#1d3036",
                    )
            left += a
        ax.set(
            yticks=[2, 1, 0],
            yticklabels=labels,
            xlabel=x_label,
            xlim=(0, max(left) * 1.02),
        )
        ax.set_title(title, fontsize=12, pad=12, loc="left")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.legend(
            loc="upper left", bbox_to_anchor=(0, -0.22), frameon=False, fontsize=9
        )
    stream = BytesIO()
    fig.savefig(stream, format="png", dpi=150, metadata={"Software": "Matplotlib"})
    plt.close(fig)
    path = HERE / "scan_and_fracture_yield.png"
    if write:
        path.write_bytes(stream.getvalue())
    elif stream.getvalue() != path.read_bytes():
        raise ValueError("Figure differs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    draw(p.parse_args().write)
