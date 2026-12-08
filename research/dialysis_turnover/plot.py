"""Plot the confirmed biopsy classifications and yield of six held review slots."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

folder = Path(__file__).resolve().parent
g = (
    pd.read_csv(folder / "strata.csv")
    .query("scope=='all'")
    .set_index("stratum")
    .loc[["pth_low", "pth_middle", "pth_high"]]
)
f = (
    pd.read_csv(folder / "selection.csv")
    .query("group=='pth_ge130'")
    .set_index("method")
)
fig, (a, b) = plt.subplots(
    1,
    2,
    figsize=(10.8, 4.4),
    layout="constrained",
    gridspec_kw={"width_ratios": [1.1, 1]},
)
y = np.arange(3)
offset = np.zeros(3)
for endpoint, color, ink in [
    ("low", "#365d81", "white"),
    ("normal", "#e1e8ea", "#252e32"),
    ("high", "#287b70", "white"),
]:
    width = 100 * g[endpoint].to_numpy() / g.n.to_numpy()
    a.barh(y, width, left=offset, color=color, label=endpoint.title(), height=0.6)
    for i, (pos, count, n) in enumerate(zip(offset, g[endpoint], g.n, strict=True)):
        if count:
            a.text(
                pos + 50 * count / n,
                i,
                str(count),
                ha="center",
                va="center",
                color=ink,
                fontsize=10,
            )
    offset += width
a.set_yticks(y, ["PTH <130 (28)", "PTH 130–600 (20)", "PTH >600 (28)"])
a.set_xlim(0, 100)
a.invert_yaxis()
a.set_xlabel("Share of each PTH group (%)")
a.set_title("Biopsy turnover in 76 people", loc="left", fontweight="bold")
a.legend(
    loc="upper center", bbox_to_anchor=(0.5, -0.20), ncols=3, frameon=False, fontsize=9
)
methods = [
    "primary_3000",
    "logistic",
    "lowest_pth",
    "lowest_ap",
    "stratum",
    "incidence",
]
vals = f.loc[methods, "found"].to_numpy()
y = np.arange(len(vals))
b.hlines(y, 0, vals, color="#c0cdd2", lw=2)
b.scatter(vals, y, color="#365d81", zorder=3)
for i, v in enumerate(vals):
    b.text(v + 0.12, i, f"{v:g}", va="center", fontsize=10)
b.set_yticks(
    y,
    [
        "ParticleGAN",
        "Logistic regression",
        "Lowest PTH",
        "Lowest total AP",
        "PTH stratum",
        "Lottery",
    ],
)
b.set_xlim(0, 4.35)
b.set_xticks([0, 1, 2, 3, 4])
b.invert_yaxis()
b.set_xlabel("Low-turnover cases found out of four")
b.set_title("Six reviews among 24 held patients", loc="left", fontweight="bold")
for ax in [a, b]:
    ax.spines[["left", "top", "right"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
fig.savefig(folder / "turnover.png", dpi=150, facecolor="white")
plt.close(fig)
