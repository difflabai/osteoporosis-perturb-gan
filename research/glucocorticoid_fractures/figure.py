"""Compare forecasts and observed fracture differences at both horizons."""

import argparse
from io import BytesIO

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from source import HERE


def figure(write):
    data = pd.read_csv(HERE / "forecast_errors.csv")
    data = data[
        (data.method == "primary_3000") & (data.forecast_months == data.target_months)
    ]
    fig, axes = plt.subplots(1, 2, figsize=(9.1, 3.55), sharey=True)
    for ax, (months, group) in zip(axes, data.groupby("target_months"), strict=True):
        x = group.set_index("endpoint").loc[["vertebral", "nonvertebral"]]
        mid = x.fewer_per100.to_numpy()
        y = np.arange(len(mid))
        ax.axvline(0, color="#89929a", lw=1, ls=":")
        ax.errorbar(
            mid,
            y + 0.08,
            xerr=np.array([mid - x.lower, x.upper - mid]),
            fmt="o",
            color="#14545f",
            lw=2,
            capsize=3,
            label="Trial (95% interval)",
        )
        ax.scatter(
            x.benefit_per100,
            y - 0.08,
            color="#a74b24",
            marker="D",
            label="Frozen ParticleGAN forecast",
            s=30,
            zorder=3,
        )
        ax.set(
            title=f"{months} months",
            xlim=(-8, 13),
            xticks=[-5, 0, 5, 10],
            yticks=y,
            yticklabels=["Spine (X-ray)", "Other fracture"],
            ylim=(1.5, -0.47),
        )
        ax.spines[["left", "right", "top"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    axes[0].legend(
        loc="lower left", bbox_to_anchor=(0.11, -0.66), ncol=2, frameon=False
    )
    fig.suptitle(
        "Fractures prevented per 100 people on teriparatide", fontsize=15, x=0.54
    )
    fig.supxlabel(
        "Positive values favor teriparatide over alendronate", y=0.17, fontsize=10
    )
    fig.subplots_adjust(top=0.75, bottom=0.32, left=0.16, right=0.98, wspace=0.18)
    output = BytesIO()
    fig.savefig(output, dpi=150, format="png")
    plt.close(fig)
    file = HERE / "fracture_forecasts.png"
    if write:
        file.write_bytes(output.getvalue())
    elif file.read_bytes() != output.getvalue():
        raise ValueError("Rendered image differs from the stored figure")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    figure(parser.parse_args().write)
