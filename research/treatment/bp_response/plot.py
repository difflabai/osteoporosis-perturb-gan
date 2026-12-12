"""Build the group-level plot from the public comparison table."""

import argparse
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
INK = "#0C2F39"
MUTED = "#475E64"
BLUE = "#006C77"
ORANGE = "#A84719"
GREY = "#CBD9D8"
ROWS = [
    ("primary", "All accepted cells", "22,753 across 17 women"),
    ("sampled", "200 sampled", "At least 500 counts per cell"),
    ("equal_depth", "Same 200, equal depth", "Exactly 500 counts per cell"),
    ("same_size", "60 random", "All accepted cells eligible"),
    ("shared_bins", "60 in shared ranges", "Any quality stratum in all 17 files"),
    ("matched", "60 matched", "Same number in each stratum"),
]


def chart(path):
    dat = pd.read_csv(path)
    fig = plt.figure(figsize=(10, 6.1), dpi=155, facecolor="white")

    def label(x, y, s, size, color=INK, weight="normal", **kw):
        fig.text(
            x, y, s, fontsize=size, fontweight=weight, va="center", color=color, **kw
        )

    label(0.041, 0.945, "OSTEOPOROSIS    /    RETROSPECTIVE CHECK", 9, BLUE, "bold")
    label(
        0.041, 0.88, "The ranking weakens when cell quality is matched", 18, INK, "bold"
    )
    label(
        0.041,
        0.814,
        "How often did a woman labeled a success score above a woman labeled a failure?",
        11,
        MUTED,
    )
    label(0.041, 0.748, "ParticleGAN 0.18.0", 10, BLUE, "bold")
    label(0.246, 0.748, "Sample quality model", 10, ORANGE, "bold")
    label(0.515, 0.748, "5 successes × 7 failures   ·   35 overlapping pairs", 9, MUTED)
    ax = fig.add_axes([0.345, 0.177, 0.468, 0.489])
    ax.set_xlim(0.33, 1.025)
    ax.set_ylim(-0.5, 5.5)
    ax.set_xticks([0.5, 0.75, 1.0], labels=["50%   chance", "75%", "100%"])
    ax.set_yticks([])
    for loc in ax.spines.values():
        loc.set_visible(False)
    ax.tick_params(axis="x", length=0, labelcolor=MUTED, labelsize=9, pad=6)
    for at in [0.5, 0.75, 1]:
        ax.axvline(
            at,
            color=MUTED if at == 0.5 else GREY,
            lw=1,
            ls=(0, (3, 3)) if at == 0.5 else "-",
            zorder=0,
        )
    for k in [1.5, 2.5, 4.5]:
        ax.axhline(k, color="#E0E8E7", lw=0.8, zorder=0)
    for k, (name, title, subtitle) in enumerate(ROWS):
        y = 5 - k
        fy = 0.177 + 0.489 * (y + 0.5) / 6
        label(0.041, fy + 0.012, title, 10.5, INK, "bold")
        label(0.041, fy - 0.017, subtitle, 8.5, MUTED)
        row = dat.loc[dat.profile == name].set_index("reference")
        v = row.loc[["v17", "technical"], "mean"].to_numpy()
        ax.plot(v, [y + 0.105, y - 0.105], lw=1.8, c=GREY, zorder=2)
        for j, (s, c, marker) in enumerate(
            zip(v, [BLUE, ORANGE], ["o", "s"], strict=True)
        ):
            ax.scatter(
                s,
                y + 0.105 - j * 0.21,
                s=69,
                c=c,
                marker=marker,
                lw=0.8,
                edgecolor="white",
                zorder=3,
            )
            label([0.858, 0.944][j], fy, f"{s:.1%}", 10, c, "bold", ha="right")
    label(0.858, 0.686, "v17", 9, BLUE, "bold", ha="right")
    label(0.944, 0.686, "Quality", 9, ORANGE, "bold", ha="right")
    label(
        0.041,
        0.083,
        "Subsets show the mean of 50 draws from the same people. Five additional women supplied the reference.",
        9,
        MUTED,
    )
    label(
        0.041,
        0.042,
        "Blood was collected after treatment. Cell selection can change both biological composition and measurement quality.",
        9,
        MUTED,
    )
    out = io.BytesIO()
    fig.savefig(out, format="png", metadata={"Software": "Matplotlib"})
    plt.close(fig)
    return out.getvalue()


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--write", action="store_true")
    args = a.parse_args()
    path = HERE / "depth.png"
    b = chart(HERE / "stability.csv")
    if args.write:
        path.write_bytes(b)
    else:
        assert path.read_bytes() == b
