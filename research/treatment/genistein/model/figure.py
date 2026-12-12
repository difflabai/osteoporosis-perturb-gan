"""Rebuild the summary of held-seed and held-culture checks without the language model."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from io import BytesIO

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

BASE = Path(__file__).resolve().parent
DOSES = ["0.00001", "0.001", "0.1", "10"]
LABEL = dict(zip(DOSES, ["10 pM", "1 nM", "100 nM", "10 µM"], strict=True))


def cells():
    a = pd.read_csv(BASE / "extended/recovery.csv").query(
        "project=='assay' and group=='measured'"
    )
    t = a.assign(
        um=a.exposure.str.split("@").str[1], match=a.closest.str.split("@").str[1]
    )
    g = t.pivot(index="um", columns="seed", values="match").loc[DOSES, [61, 127, 293]]
    b = pd.read_csv(BASE / "similarities.csv", dtype=str)
    b = (
        b[(b.hour == "24") & (b.comparison == "extended_decoded")]
        .set_index("measured_um")
        .loc[DOSES]
    )
    answers = b[["centered_" + k for k in DOSES]].astype(float).to_numpy()
    assert np.array_equal(
        b.nearest_um.to_numpy(), np.array(DOSES)[answers.argmax(axis=1)]
    )
    g["arrays"] = b.nearest_um
    assert (
        (g.iloc[:, :3].values == np.asarray(DOSES)[:, None]).sum()
        == a.correct.sum()
        == 10
    )
    assert (g.arrays.to_numpy() == g.index).sum() == 1
    return g


def render():
    table = cells()
    ink = "#132c44"
    dim = "#435c71"
    yes = "#006858"
    no = "#964928"
    f = plt.figure(figsize=(11.4, 6.55), facecolor="white", dpi=160)
    ax = f.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_axis_off()

    def note(x, y, t, n=11, c=ink, bold=False, middle=False):
        ax.text(
            x,
            y,
            t,
            ha="center" if middle else "left",
            va="center",
            color=c,
            fontweight="bold" if bold else "normal",
            fontsize=n,
        )

    note(
        0.048,
        0.935,
        "GENISTEIN     /     24 HOURS     /     ISHIKAWA CELLS",
        10,
        yes,
        True,
    )
    note(
        0.048,
        0.86,
        "CellGemma repeated the dose signal but missed it in culture",
        20,
        ink,
        True,
    )
    note(
        0.048,
        0.796,
        "Each cell names the closest predicted concentration, chosen from the four doses on the left.",
        12,
        dim,
    )
    columns = [0.30, 0.463, 0.626, 0.853]
    note(0.05, 0.61, "Source dose", 11, dim, True)
    note(
        0.463, 0.693, "Held model runs     ·     10 of 12 correct", 14, ink, True, True
    )
    note(0.853, 0.693, "Measured RNA", 14, ink, True, True)
    ax.plot([0.204, 0.723], [0.654, 0.654], color="#c1d0dc", lw=1)
    ax.plot([0.76, 0.947], [0.654, 0.654], color="#c1d0dc", lw=1)
    for x, name in zip(
        columns, ["Seed 61", "Seed 127", "Seed 293", "1 of 4 correct"], strict=True
    ):
        note(x, 0.609, name, 11, dim, True, True)
    for i, (key, row) in enumerate(table.iterrows()):
        y = 0.528 - i * 0.10
        note(0.05, y, LABEL[key], 13, ink, True)
        for j, (x, a) in enumerate(zip(columns, row, strict=True)):
            good = key == a
            w = 0.15 if j < 3 else 0.184
            ax.add_patch(
                FancyBboxPatch(
                    (x - w / 2, y - 0.039),
                    w,
                    0.078,
                    boxstyle="round,pad=0.003,rounding_size=0.009",
                    facecolor="#ddf2eb" if good else "#fbe9df",
                    linewidth=0,
                )
            )
            note(x, y, LABEL[a], 13, yes if good else no, True, True)
    note(0.05, 0.143, "Match", 11, yes, True)
    note(0.141, 0.143, "Mismatch", 11, no, True)
    note(
        0.270,
        0.143,
        "One cell line, four arrays per condition. The three seeds reuse the same prompt profile.",
        10.6,
        dim,
    )
    note(
        0.05,
        0.079,
        "GSE71717   /   15,093 genes   /   Centered cosine similarity   /   CellGemma E4B, 8,192-token limit",
        10.7,
        dim,
    )
    data = BytesIO()
    f.savefig(data, format="png", dpi=160)
    plt.close(f)
    return data.getvalue()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    dest = BASE / "held.png"
    img = render()
    if args.write:
        dest.write_bytes(img)
    assert dest.read_bytes() == img
