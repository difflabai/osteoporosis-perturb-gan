"""Two separate questions for the same 39 biopsies. Aggregate files only."""

import argparse
import io
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
NAVY = "#113149"
BLUE = "#285893"
TEAL = "#007367"
GRAY = "#526775"


def figure():
    a = pd.read_csv(HERE / "estradiol.csv")
    left = a[a.scope.eq("all") & a.contrast.eq("treatment")].set_index(
        "score", verify_integrity=True
    )
    symbols = pd.read_csv(HERE / "symbol_check.csv")
    right = pd.read_csv(HERE / "transfer_metrics.csv").set_index(
        ["view", "model"], verify_integrity=True
    )
    if (
        set(left.active_n) != {20}
        or set(left.control_n) != {19}
        or set(right.genes) != {943}
    ):
        raise ValueError("Subjects or symbols changed")
    fig = plt.figure(figsize=(12, 7.2), facecolor="white")
    x = fig.add_axes([0.249, 0.23, 0.205, 0.47])
    y = fig.add_axes([0.728, 0.23, 0.187, 0.47])

    def tag(u, v, text, size=10, color=GRAY, b=False):
        fig.text(
            u,
            v,
            text,
            fontsize=size,
            color=color,
            va="center",
            fontweight="bold" if b else "normal",
        )

    def dot(ax, n, txt, r, c, k, fmt):
        a, b, t = r[k + "_low"], r[k + "_high"], r[k]
        if not a <= t <= b:
            raise ValueError("Interval")
        ax.plot([a, b], [n, n], lw=3, color=c, solid_capstyle="round")
        ax.scatter(t, n, color=c, s=82, zorder=4, edgecolor="white", linewidth=1)
        ax.text(
            -0.055,
            n,
            txt,
            transform=ax.get_yaxis_transform(),
            ha="right",
            va="center",
            fontsize=10,
            color=NAVY,
        )
        ax.text(
            1.033,
            n,
            format(t, fmt),
            transform=ax.get_yaxis_transform(),
            ha="left",
            va="center",
            fontsize=10,
            color=c,
            fontweight="bold",
        )

    tag(0.045, 0.925, "What could the models detect in human bone?", 20, NAVY, True)
    tag(
        0.045,
        0.861,
        "Biopsies after three weeks of estradiol in 20 healthy postmenopausal women, compared with 19 untreated women.",
        11,
    )
    tag(0.045, 0.773, "How often was the treated score lower?", 12, NAVY, True)
    tag(0.551, 0.773, "Did the forecast match the RNA change?", 12, NAVY, True)
    tag(0.045, 0.727, "A lower breakdown score was expected.", 10)
    tag(0.551, 0.727, "Cosine across 943 genes. Higher is better.", 10)
    for ax, center in [(x, 0.5), (y, 0)]:
        ax.set_ylim(4.5, -0.5)
        ax.set_yticks([])
        ax.spines[:].set_visible(False)
        ax.tick_params(axis="x", length=0, labelsize=9, colors=GRAY)
        ax.axvline(center, color="#8898a4", linestyle="--", lw=1.1, zorder=-2)
    x.set_xlim(0.19, 0.93)
    x.set_xticks([0.2, 0.35, 0.5, 0.65, 0.8], ["20%", "35%", "50%", "65%", "80%"])
    y.set_xlim(-0.1, 0.1)
    y.set_xticks([-0.1, -0.05, 0, 0.05, 0.1], ["−.10", "−.05", "0", ".05", ".10"])
    eight = symbols[
        (symbols.reference == "estradiol") & (symbols.check == "all eight")
    ].iloc[0]
    for i, (k, name) in enumerate(
        [
            ("separate 3000", "ParticleGAN"),
            ("direct", "Measured profile"),
            ("resorption", "Breakdown · 6 genes"),
            (None, "Breakdown · 8 genes*"),
            ("formation", "Formation · 8 genes"),
        ]
    ):
        dot(
            x,
            i,
            name,
            left.loc[k] if k else eight,
            TEAL if i in (2, 3) else BLUE,
            "lower_rate",
            ".1%",
        )
    for i, (m, name) in enumerate(
        [
            ("Linked with ParticleGAN", "ParticleGAN link"),
            ("Linked with measured state", "Measured link"),
            ("Combined chemistry", "Chemistry"),
            ("Fingerprint", "Fingerprint"),
            ("Training mean", "Mean response"),
        ]
    ):
        dot(
            y,
            i,
            name,
            right.loc[("full", "THP1|" + m)],
            TEAL if i == 3 else BLUE,
            "cosine",
            ".3f",
        )
    tag(
        0.045,
        0.134,
        "Bars show 95% intervals from 5,000 resamples of women within groups. Reference lines mark 50% and zero agreement.",
        9.8,
    )
    tag(
        0.045,
        0.089,
        "* Two former gene names were recovered after the planned analysis. Neither comparison measures fracture risk or repair.",
        9.8,
    )
    tag(
        0.045,
        0.047,
        "Data from Farr et al. (2015), GSE72815. Projections and predictions by DiffLab.",
        9,
        GRAY,
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=145, metadata={"Software": "DiffLab"})
    plt.close(fig)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    f = HERE / "estradiol.png"
    out = figure()
    if args.write:
        f.write_bytes(out)
    if f.read_bytes() != out:
        raise ValueError("Figure changed")
