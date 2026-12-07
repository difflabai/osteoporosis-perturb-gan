"""Draw the crude radiographic incidence and the two source-only forecasts."""

import csv
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
with (root / "forecasts.csv").open() as f:
    rows = list(csv.DictReader(f))


def column(key):
    return np.array([float(r[key]) for r in rows])


x = np.arange(6)
fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
obs = column("northern_rate")
ax.errorbar(
    x + 0.06,
    obs,
    yerr=[obs - column("ci_low"), column("ci_high") - obs],
    color="#116455",
    fmt="o",
    elinewidth=1.6,
    capsize=4,
    label="Northern California, observed (95% CI)",
    zorder=3,
)
ax.plot(
    x,
    column("raw"),
    color="#a15e0d",
    marker="s",
    ls="--",
    label="Southern California, observed",
)
ax.plot(
    x - 0.06,
    column("enriched_primary_3000"),
    color="#744a88",
    marker="D",
    ls=":",
    label="ParticleGAN trained in Southern California",
)
ax.set(
    xticks=x,
    xticklabels=[r["exposure_years"] for r in rows],
    xlabel="Years of bisphosphonate exposure",
    ylabel="Fractures per 100,000 person-years",
    ylim=(0, None),
)
ax.spines[["top", "right"]].set_visible(False)
ax.set_axisbelow(True)
ax.grid(axis="y", color="#dcdcdc", linewidth=0.7)
ax.legend(frameon=False, loc="upper left", fontsize=9)
ax.set_title(
    "Atypical femur fractures confirmed on X-rays",
    loc="left",
    fontweight="bold",
    pad=12,
)
fig.savefig(root / "incidence.png", dpi=155)
