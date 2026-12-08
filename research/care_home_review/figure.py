"""Plot one-year hip-fracture coverage as review capacity changes."""

import argparse

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from score import capture
from source import HERE


def draw(path):
    original = pd.read_csv(HERE / "forecasts.csv")
    revised = pd.read_csv(HERE / "retabulated_forecasts.csv")
    evidence = pd.read_csv(HERE / "validation.csv")
    series = [
        ("Original fracture scale", original.query("method=='FRS'"), "#245f75", "-"),
        (
            "Frozen ParticleGAN",
            original.query(
                "method=='conditional' and setting=='primary' and seed=='ensemble' and step==3000"
            ),
            "#bb573c",
            "--",
        ),
        (
            "Revised Ontario rates",
            revised.query("method=='empirical'"),
            "#427357",
            "-.",
        ),
        (
            "Refitted ParticleGAN",
            revised.query(
                "method=='retabulated' and setting=='primary' and seed=='ensemble' and step==3000"
            ),
            "#68588a",
            ":",
        ),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.9), sharey=True)
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.23, top=0.79, wspace=0.11)
    for ax, (code, label) in zip(
        axes, [("BC", "British Columbia"), ("MB", "Manitoba")], strict=True
    ):
        d = evidence.query("province==@code").sort_values("level")
        total = int(d.province_total.iloc[0])
        cases = d.hip.to_numpy()
        ax.plot([0, 100], [0, 100], color="#aaa", lw=1.1, label="Unprioritized")
        for name, f, color, style in series:
            rank = np.r_[-np.inf, f.sort_values("level").rank_by.to_numpy()]
            values = (
                np.array(
                    [
                        capture(
                            rank,
                            cases,
                            d.n_low.to_numpy(),
                            d.n_high.to_numpy(),
                            total,
                            round(x * total / 100),
                        )
                        for x in range(101)
                    ]
                )
                * 100
                / cases.sum()
            )
            ax.fill_between(
                range(101), values[:, 0], values[:, 1], color=color, alpha=0.12
            )
            ax.plot(
                range(101),
                values.mean(1),
                color=color,
                linestyle=style,
                lw=2,
                label=name,
            )
        ax.axvline(25, lw=0.85, color="#777", alpha=0.6)
        ax.set_title(
            f"{label} · {cases.sum()} hip fractures", fontsize=12, loc="left", pad=8
        )
        ax.set(
            xlim=(0, 100),
            ylim=(0, 101),
            xlabel="Share of residents reviewed (%)",
            xticks=[0, 25, 50, 75, 100],
            yticks=[0, 20, 40, 60, 80, 100],
        )
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#ddd", lw=0.6)
    axes[0].set_ylabel("Share of future hip fractures reached (%)")
    fig.suptitle(
        "How far a prioritized care-home review can reach",
        x=0.04,
        y=0.97,
        ha="left",
        fontsize=16,
        fontweight="bold",
    )
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="lower center",
        ncol=3,
        frameon=False,
        fontsize=9,
    )
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", nargs="?", default=HERE / "review.png")
    draw(p.parse_args().path)
