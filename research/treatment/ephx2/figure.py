"""Compact visual comparison of measured response and model directions."""

import argparse
import io

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from bars import HERE, MARKERS

INK = "#18354a"
GRAY = "#506779"
TEAL = "#006e67"
GOLD = "#a5520e"
FILL = "#eff4f6"


def canvas():
    z = pd.read_csv(HERE / "responses.csv")
    d = pd.read_csv(HERE / "effect.csv")
    v = pd.read_csv(HERE / "cell_check.csv")
    fig = plt.figure(figsize=(11, 6.4), facecolor="white")
    fig.text(
        0.052,
        0.919,
        "At 0.1 µM TPPU, RNA fell more than cell counts",
        fontsize=21,
        weight="bold",
        color=INK,
    )
    fig.text(
        0.053,
        0.865,
        "Published mouse data and predictions for two human cell profiles at the lowest concentration",
        fontsize=12,
        color=GRAY,
    )
    left = fig.add_axes((0.105, 0.254, 0.38, 0.47))
    fig.text(0.052, 0.776, "A   Mouse cells", weight="bold", color=INK, fontsize=14)
    left.set_xlim(-0.45, 2.45)
    left.set_ylim(-0.035, 1.12)
    left.set_xticks([0, 1, 2], ["0.1 µM", "1 µM", "10 µM"])
    left.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "25", "50", "75", "100%"])
    left.set_ylabel("Relative to matched control", fontsize=11, labelpad=6, color=GRAY)
    left.tick_params(axis="both", labelsize=10, length=0, pad=6, colors=INK)
    left.spines[:].set_visible(False)
    left.grid(axis="y", color="#d6dfe6", lw=0.85, zorder=0)
    left.set_axisbelow(True)
    for i, row in enumerate(v.itertuples()):
        vals = (
            d[d.measurement.isin(MARKERS) & d.um.eq(row.um)]
            .set_index("measurement")
            .loc[MARKERS]
            .relative.to_numpy()
        )
        assert len(vals) == 8
        left.scatter(
            np.linspace(i - 0.23, i + 0.23, 8),
            np.sort(vals),
            s=27,
            color=TEAL,
            alpha=0.64,
            edgecolor="none",
            zorder=2,
        )
        left.hlines(np.median(vals), i - 0.31, i + 0.31, color=TEAL, lw=2.5, zorder=3)
        b = 1 - row.fraction_fewer
        left.errorbar(
            i,
            b,
            yerr=[[b - 1 + row.max_fewer], [1 - row.min_fewer - b]],
            color=GOLD,
            capsize=4,
            fmt="D",
            ms=7,
            zorder=4,
        )
        left.text(
            i,
            b + 0.055,
            f"{b:.0%}",
            ha="center",
            va="bottom",
            fontsize=10.5,
            weight="bold",
            color=GOLD,
        )
    fig.text(
        0.067, 0.159, "◆  TRAP-positive count", weight="bold", fontsize=10, color=GOLD
    )
    fig.text(0.268, 0.159, "●  Eight RNA markers and median", fontsize=10, color=TEAL)
    fig.text(
        0.549, 0.776, "B   Direction at 0.1 µM", weight="bold", color=INK, fontsize=14
    )
    grid = fig.add_axes((0.55, 0.19, 0.415, 0.541))
    grid.set_xlim(0, 1)
    grid.set_ylim(-1, 9)
    grid.axis("off")

    def vec(p):
        return (
            z.loc[(z.omit == 0) & (z.profile == p) & (z.cap == 8192)]
            .set_index("gene")
            .loc[MARKERS, "TPPU"]
            .to_numpy()
        )

    a = vec("day9")
    b = vec("oc_like")
    m = (
        d.loc[d.um.eq(0.1)].set_index("measurement").loc[MARKERS, "relative"].to_numpy()
        - 1
    )
    spots = [0.35, 0.516, 0.693, 0.90]
    for x, col in zip(spots, ["Mouse", "Day 9", "OC-like", "Mean"], strict=True):
        grid.text(
            x,
            8.5,
            col,
            ha="center",
            va="center",
            fontsize=10.0,
            color=INK,
            weight="bold",
        )
    for i, g in enumerate(MARKERS):
        y = 7.4 - i
        if i % 2 == 0:
            grid.axhspan(y - 0.495, y + 0.495, color=FILL, ec="none")
        grid.text(0.018, y, g, va="center", fontsize=10.4, weight="bold", color=INK)
        for x, r in zip(spots, [m[i], a[i], b[i], (a[i] + b[i]) / 2], strict=True):
            s, c = ("↓", TEAL) if r < 0 else ("↑", GOLD) if r > 0 else ("·", GRAY)
            grid.text(
                x, y, s, ha="center", va="center", fontsize=15.0, color=c, weight="bold"
            )
    fig.text(
        0.555,
        0.159,
        "CellGemma predictions in the last three columns     ·  Zero",
        fontsize=9.8,
        color=GRAY,
    )
    fig.text(
        0.053,
        0.085,
        "Heights estimated from Figures 1–2 of Martins et al. (2026), doi.org/10.1016/j.jpet.2026.103835. RNA at 24 or 72 hours.",
        color=GRAY,
        fontsize=9.55,
    )
    fig.text(
        0.053,
        0.047,
        "Counts at five days. Different time points and species. No direct erosion or human fracture outcome. CellGemma cap of 8,192 tokens.",
        color=GRAY,
        fontsize=9.55,
    )
    out = io.BytesIO()
    fig.savefig(out, format="png", dpi=160)
    plt.close(fig)
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "response.png"
    content = canvas()
    if args.write:
        path.write_bytes(content)
    elif content != path.read_bytes():
        raise ValueError("Figure drift")
