"""Stand-alone replot of digitized data with the locked rank predictions."""

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from probes import HERE


def run():
    health = (
        pd.read_csv(HERE / "viability.csv")
        .query("panel=='1E'")
        .set_index("name")
        .relative_pct
    )
    dark = "#132f47"
    muted = "#485e74"
    green = "#006f63"
    ochre = "#ad530a"
    light = "#dae3e9"
    mpl.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "text.color": dark,
            "axes.labelcolor": dark,
            "ytick.color": dark,
            "xtick.color": muted,
        }
    )
    df = (
        pd.read_csv(HERE / "assays.csv")
        .query("measure=='erosion' and source=='red'")
        .sort_values("agonist")
    )
    marks = pd.read_csv(HERE / "digitized.csv").query("measure=='erosion'")
    ranks = (
        pd.read_csv(HERE / "allocation.csv")
        .query("rule=='v17' and check=='full'")
        .set_index("name")
    )
    fig = plt.figure(figsize=(12, 6.45), facecolor="white")

    def txt(x, y, s, **kw):
        fig.text(x, y, s, **kw)

    txt(0.045, 0.927, "Which probe left the least erosion?", size=21, weight="bold")
    txt(
        0.045,
        0.868,
        "Human osteoclasts on bovine bone, 72 h   /   Five points per erosion group   /   10 µM per agonist",
        size=12,
        color=muted,
    )
    ax = fig.add_axes([0.17, 0.28, 0.405, 0.447])
    ax.set_xlim(0, 6.85)
    ax.set_xticks(np.arange(7))
    ax.set_ylim(4.62, -0.62)
    ax.set_yticks(range(5), ["Vehicle", *df.name])
    ax.tick_params(length=0, pad=10)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=light, linewidth=0.9)
    ax.set_frame_on(False)
    ax.set_xlabel("Eroded surface (%)    ·    Lower is better", labelpad=10)
    for i, k in enumerate(["shared", *df.name]):
        cloud = marks[
            (marks.name == k) & (marks.group != "combination")
        ].estimated.to_numpy()
        assert len(cloud) == 5
        clr = muted if i == 0 else green
        red = df.vehicle.iloc[0] if i == 0 else df.agonist.iloc[i - 1]
        ax.scatter(
            np.sort(cloud),
            i + np.array([0.09, -0.13, 0.16, -0.16, 0.02]),
            s=45,
            color=clr,
            edgecolor="white",
            lw=0.6,
            zorder=3,
        )
        ax.plot([red] * 2, [i - 0.27, i + 0.27], lw=2.4, color=ochre, zorder=4)
        if i == 0:
            continue
        y = (
            fig.transFigure.inverted().transform(ax.transData.transform((0, i)))[1]
            - 0.009
        )
        for x, s in [
            (0.606, str(int(ranks.loc[k, "rank"]))),
            (0.702, str(i)),
            (0.805, f"{df.agonist_drop_pct.iloc[i - 1]:.1f}%"),
            (0.924, f"{health[k]:.1f}%"),
        ]:
            txt(
                x,
                y,
                s,
                ha="center",
                color=ochre
                if x > 0.9 and health[k] < 70
                else green
                if i == 1
                else dark,
                weight="bold" if i == 1 else "normal",
                size=13,
            )
    txt(0.17, 0.765, "●   Plotted donor", color=green, weight="bold")
    txt(0.337, 0.765, "┃  Published summary", color=ochre, weight="bold")
    for x, s in [
        (0.606, "Model\nrank"),
        (0.702, "Erosion\nrank"),
        (0.805, "Less\nerosion"),
        (0.924, "Viability*\nvs vehicle"),
    ]:
        txt(x, 0.663, s, ha="center", color=muted, weight="bold")
    txt(
        0.045,
        0.105,
        "ParticleGAN 0.18.0 + CellGemma picked TUG-891. Its low viability signal complicates interpretation.",
        weight="bold",
        size=11,
    )
    txt(
        0.045,
        0.060,
        "*Separate 72 h assay, three points per group. Erosion lines track the visible means. The median order agrees.",
        color=muted,
        size=10,
    )
    txt(
        0.045,
        0.024,
        "Adapted from Price et al., J Mol Endocrinol (2025), Figs. 1E and 5, doi.org/10.1530/JME-24-0143, CC BY 4.0. Retrospective analysis.",
        color=muted,
        size=9,
    )
    fig.savefig(HERE / "erosion.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    run()
