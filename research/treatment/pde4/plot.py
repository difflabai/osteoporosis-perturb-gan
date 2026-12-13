"""Plot the study's count controls separately from the mouse readout."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from readings import AP, PDF, ROOT


def draw():
    q = pd.read_csv(ROOT / "human.csv")
    m = q[q.file.eq(PDF)].set_index("key").loc[AP]
    t = pd.read_csv(ROOT / "relative.csv")
    p = t[t.measure.eq("mouse line pit area")].set_index("key").loc[AP]
    ink = "#162d43"
    red = "#ae461e"
    blue = "#1e618c"
    green = "#087567"
    gray = "#577084"
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "text.color": ink,
            "xtick.color": ink,
            "ytick.color": gray,
            "axes.labelcolor": ink,
            "axes.spines.top": False,
            "axes.spines.bottom": False,
            "axes.spines.left": False,
            "axes.spines.right": False,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
        }
    )
    fig = plt.figure(figsize=(11.7, 6.8), facecolor="white")

    def label(x, y, text, size=11, b=False, color=ink, **kw):
        fig.text(
            x,
            y,
            text,
            fontsize=size,
            weight="bold" if b else "normal",
            color=color,
            **kw,
        )

    label(
        0.05,
        0.92,
        "Apremilast reduced total cells alongside osteoclast counts",
        19,
        True,
    )
    label(
        0.05,
        0.86,
        "At 0.1 µM, the total cell count fell further than the TRAP-positive count. Pit area was close to control.",
        11.5,
    )
    label(0.05, 0.761, "A    Human marrow, 7 days", 14, True)
    label(0.585, 0.761, "B    Mouse cell line, 7 days", 14, True)
    ax = fig.add_axes([0.096, 0.284, 0.41, 0.35])
    bx = fig.add_axes([0.623, 0.284, 0.33, 0.35])
    ii = np.arange(3)

    def bars(a, off, mid, low, high, w, col, fmt):
        x = ii + off
        a.bar(x, mid, width=w, color=col, zorder=2)
        a.errorbar(
            x,
            mid,
            yerr=[mid - low, high - mid],
            fmt="none",
            color=ink,
            capsize=3,
            lw=1.1,
            zorder=3,
        )
        for i, v, h in zip(x, mid, high, strict=True):
            a.text(
                i,
                h + 0.036,
                fmt.format(v * 100),
                ha="center",
                va="bottom",
                weight="bold",
                color=col,
                size=10,
            )

    for a in [ax, bx]:
        a.set_xlim(-0.55, 2.55)
        a.set_ylim(0, 1.28)
        a.set_xticks(ii, ["0.1 µM", "1 µM", "10 µM"])
        a.set_yticks([0, 0.25, 0.50, 0.75, 1], labels=["0", "25", "50", "75", "100%"])
        a.grid(axis="y", color="#d8e3e6", lw=0.8, zorder=0)
        a.axhline(1, ls=(0, (3, 2)), color=gray, lw=1)
        a.axvspan(-0.45, 0.45, color="#e9f5f1", zorder=-1)
    label(0.096, 0.685, "TRAP-positive cells", 10.8, True, blue)
    label(0.304, 0.685, "Total cells", 10.8, True, red)
    label(0.624, 0.685, "Pit area relative to control", 10.8, True, green)
    bars(ax, -0.145, m.trap, m.trap_low, m.trap_high, 0.255, blue, "{:.0f}%")
    bars(ax, 0.145, m.total, m.total_low, m.total_high, 0.255, red, "{:.0f}%")
    bars(bx, 0, p["mean"], p.low, p.high, 0.45, green, "{:.0f}%")
    label(
        0.05,
        0.19,
        "The shaded nominal level is below the estimated mean free plasma exposure. Human marrow exposure is unknown.",
        10,
    )
    label(
        0.05,
        0.135,
        "Lines show ±2 pixels on each bar and its reference. Sampling variability is additional. Each panel uses its own control.",
        10,
    )
    label(
        0.05,
        0.08,
        "Source   Arthritis cell study, Figure 2a, b and d   •   PMC6391542   •   Published text gives 22% less pitting at 10 µM.",
        9.6,
        False,
        gray,
    )
    fig.savefig(ROOT / "counts.png", dpi=143)
    plt.close(fig)


if __name__ == "__main__":
    draw()
