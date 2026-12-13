"""Plot the exact choices in the historical ten-slot comparison."""

import csv
import json
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent
ROUND = ROOT.parents[2] / "rounds" / "2026-12-13-coverage"
INK, MUTED, LINE = "#122e42", "#496274", "#cddbe1"
TEAL, RUST, GRAY = "#006e67", "#aa3d21", "#e6edf1"

# Use the locked order, including regression fill-ins after removing duplicates.
ROWS = [
    ("Initial measurement", "Initial MTS alone"),
    ("Supervised ridge", "Regression alone"),
    ("Ridge + Game settings within assay", "+ Game controller · 22"),
    ("Ridge + Game settings within assay (251)", "+ Game controller · 251"),
    ("Ridge + Half initial families, Supervised ridge", "+ Smaller regression"),
    ("Ridge + Half initial families, Elite mean (251)", "+ Starter average · 251"),
]


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def draw():
    choices = json.loads((ROUND / "picks.json").read_text())
    data = {r["id"]: r for r in read(ROOT.parent / "measured.csv")}
    scores = {r["method"]: r for r in read(ROOT / "coverage.csv") if r["n"] == "10"}
    fig = Figure(figsize=(12, 7.05), dpi=155, facecolor="white")
    FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(705, 0))
    ax.set_axis_off()

    def label(x, y, s, size=11, color=INK, bold=False, center=False):
        ax.text(
            x,
            y,
            s,
            ha="center" if center else "left",
            va="center",
            fontfamily="DejaVu Sans",
            fontsize=size,
            color=color,
            weight="bold" if bold else "normal",
        )

    def box(x, y, w, h, color):
        ax.add_patch(
            FancyBboxPatch(
                (x - w / 2, y - h / 2),
                w,
                h,
                boxstyle="round,pad=0,rounding_size=5",
                fc=color,
                ec="none",
            )
        )

    label(
        42,
        36,
        "BONE MARKERS     /     HISTORICAL SCREEN     /     EXPLORATORY",
        10,
        TEAL,
        True,
    )
    label(
        42, 84, "Three different rankings found eight hits in ten slots", 21, INK, True
    )
    label(
        42,
        125,
        "Each box shows a compound number from the published study. Read from left to right in selection order.",
        12,
        MUTED,
    )
    for x, name, color in [
        (49, "Hit", TEAL),
        (139, "Warning", RUST),
        (288, "Neither", GRAY),
    ]:
        box(x, 168, 17, 17, color)
        label(x + 19, 168, name, 11)
    for x, name in [
        (456, "First five"),
        (789, "Next five"),
        (1010, "Hits"),
        (1110, "Warnings"),
    ]:
        label(x, 211, name, 10.5, MUTED, True, True)
    ax.plot([42, 1157], [230, 230], color=LINE, lw=1)
    for idx, ((key, name), y) in enumerate(zip(ROWS, (262, 314, 416, 468, 520, 572))):
        ids = choices[key]
        if len(set(ids)) != 10 or len(ids) != 10:
            raise ValueError("Invalid ten-slot list")
        if idx >= 2 and ids[:5] != choices["Supervised ridge"][:5]:
            raise ValueError("Regression choices changed")
        label(42, y, name, 11.4, INK, idx in (2, 3))
        hits = flags = 0
        for i, ident in enumerate(ids):
            row = data[ident]
            hit, flag = row["outcome"] == "pass", row["warning"] == "True"
            if (hit and flag) or row["outcome"] == "unknown":
                raise ValueError(
                    "Display requires mutually exclusive, observed outcomes"
                )
            hits += hit
            flags += flag
            x = 336 + 60 * i + 33 * (i >= 5)
            box(x, y, 53, 41, TEAL if hit else RUST if flag else GRAY)
            label(x, y, row["number"], 11, "white" if hit or flag else INK, True, True)
        if (hits, flags) != (int(scores[key]["hits"]), int(scores[key]["warnings"])):
            raise ValueError("Figure disagrees with coverage table")
        label(1010, y, str(hits), 13, TEAL, True, True)
        label(1110, y, str(flags), 13, RUST if flags else MUTED, True, True)
    label(42, 368, "FIRST FIVE FROM REGRESSION, THEN A SECOND RANKING", 10, MUTED, True)
    ax.plot([42, 1157], [612, 612], color=LINE, lw=1)
    label(
        42,
        640,
        "The first game controller added RG-108 (64) and DMOG (79). The other run missed both.",
        12,
        INK,
        True,
    )
    label(
        42,
        674,
        "Dhaliwal et al. (2018)  ·  A hit requires ALP per DNA at least equal to control and both MTS readings at least 80%.",
        10,
        MUTED,
    )
    fig.savefig(ROOT / "coverage.png", metadata={"Software": "Matplotlib"})


if __name__ == "__main__":
    draw()
