"""Make a public aggregate comparison of ranking and calibration."""

import argparse
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
INK = "#122E3A"
GREY = "#456071"
LINE = "#D9E3E7"
LIGHT = "#EAF4F2"
ACCENT = "#006D67"
ORANGE = "#B4451D"
MODELS = [
    ("genes", "Six variants"),
    ("only_FDPS", "FDPS alone"),
    ("clinical_genes", "Clinical + six"),
    ("clinical", "Clinical alone"),
]


def draw():
    tab = (
        pd.read_csv(HERE / "classification.csv")
        .query("design=='external'")
        .set_index(["destination", "method"])
    )
    fig = plt.figure(figsize=(11.4, 7.5), dpi=164, facecolor="white")

    def text(x, y, label, size, color=INK, weight="normal", ha="left", **kw):
        fig.text(
            x,
            y,
            label,
            fontsize=size,
            fontweight=weight,
            color=color,
            ha=ha,
            va="center",
            **kw,
        )

    def line(x1, y, x2):
        fig.add_artist(
            Line2D([x1, x2], [y, y], color=LINE, transform=fig.transFigure, lw=1)
        )

    text(
        0.043,
        0.95,
        "OSTEOPOROSIS     /     RESPONSE TO BISPHOSPHONATES",
        10,
        ACCENT,
        "bold",
    )
    text(
        0.043,
        0.887,
        "Six variants ranked spine density loss across countries",
        21,
        INK,
        "bold",
    )
    text(
        0.043,
        0.827,
        "The model misestimated how common loss was in both groups. The study excluded small changes.",
        12,
        GREY,
    )
    line(0.043, 0.783, 0.957)
    text(
        0.043,
        0.737,
        "How often did a woman with loss score higher than a woman with gain?",
        14,
        INK,
        "bold",
    )
    text(
        0.043,
        0.694,
        "AUC counts a tie as half a win. The dashed line marks chance. Whiskers show 95% intervals with each trained model fixed.",
        9.6,
        GREY,
    )
    for i, (key, label, source) in enumerate(
        [("BY", "Belarus", "Lithuania"), ("LT", "Lithuania", "Belarus")]
    ):
        start = 0.043 + i * 0.478
        base = tab.loc[(key, "genes")]
        text(start, 0.630, f"{label}  ·  {int(base.n)} women", 13, INK, "bold")
        text(start + 0.430, 0.630, "Trained in " + source, 9.3, GREY, ha="right")
        ax = fig.add_axes([start + 0.142, 0.384, 0.235, 0.205])
        ax.set(xlim=(0.2, 1), ylim=(-0.5, 3.5))
        ax.axhspan(2.5, 3.5, color=LIGHT)
        for xx in [0.25, 0.75, 1.0]:
            ax.axvline(xx, color=LINE, lw=0.7)
        ax.axvline(0.5, color=GREY, lw=1, ls=(0, (4, 3)))
        for j, (name, display) in enumerate(MODELS):
            y = 3 - j
            r = tab.loc[(key, name)]
            c = ACCENT if j == 0 else GREY
            weight = "bold" if j == 0 else "normal"
            text(start, 0.384 + 0.205 * (y + 0.5) / 4, display, 10, c, weight)
            ax.plot(
                [r.auc_low, r.auc_high], [y, y], color=c, lw=2, solid_capstyle="round"
            )
            ax.plot(
                r.auc,
                y,
                "o",
                color=c,
                markeredgecolor="white",
                markeredgewidth=0.8,
                ms=9,
            )
            text(
                start + 0.430,
                0.384 + 0.205 * (y + 0.5) / 4,
                f"{r.auc:.3f}",
                10,
                c,
                weight,
                "right",
            )
        ax.spines[:].set_visible(False)
        ax.set_xticks([0.25, 0.50, 0.75, 1.0], ["0.25", "0.50", "0.75", "1.00"])
        ax.tick_params(axis="both", length=0, labelsize=9, colors=GREY, pad=4)
        ax.set_yticks([])
        gap = base.gap * 100
        fig.add_artist(
            Rectangle(
                (start, 0.184),
                0.431,
                0.080,
                transform=fig.transFigure,
                facecolor="#F4F7F8",
                edgecolor="none",
                zorder=-1,
            )
        )
        text(
            start + 0.012,
            0.224,
            f"{base.estimated:.1%} predicted",
            10.5,
            ACCENT,
            "bold",
        )
        text(start + 0.163, 0.224, f"{base.observed:.1%} observed", 10.5, INK, "bold")
        text(
            start + 0.420,
            0.224,
            f"{gap:+.1f} pp".replace("-", "−"),
            10.7,
            ORANGE,
            "bold",
            ha="right",
        )
    text(
        0.043,
        0.302,
        "How many women lost spine density?   ·   Six-variant model",
        13.5,
        INK,
        "bold",
    )
    text(
        0.043,
        0.145,
        "Differences are in percentage points (pp). The clinical + six model was primary. It missed the 0.70 AUC threshold in Belarus.",
        9.4,
        GREY,
    )
    line(0.043, 0.116, 0.957)
    text(
        0.043,
        0.081,
        "201 women in one retrospective study. Only changes beyond ±3.1% were represented. No untreated group or fracture endpoint.",
        9.5,
        INK,
    )
    text(
        0.043,
        0.044,
        "DiffLab secondary analysis   /   Marozik et al., PLOS ONE 2019   /   doi.org/10.5281/zenodo.3354118   /   CC BY 4.0",
        8.8,
        GREY,
    )
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", metadata={"Software": "DiffLab"})
    plt.close(fig)
    return buffer.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    image = draw()
    dest = HERE / "countries.png"
    if p.parse_args().write:
        dest.write_bytes(image)
    else:
        assert dest.read_bytes() == image
