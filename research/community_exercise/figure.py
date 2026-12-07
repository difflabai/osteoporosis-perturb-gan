"""Draw absolute program effects with independent-binomial Newcombe intervals."""

import json
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
results = json.loads((ROOT / "clinical.json").read_text())
fig, ax = plt.subplots(figsize=(9.1, 4.65))
fig.subplots_adjust(left=0.37, right=0.95, bottom=0.21, top=0.83)
groups = [
    ("Oregon · therapeutic tai ji quan", None),
    ("At least two falls vs stretching", results["oregon"]["stretch"]["recurrent"]),
    (
        "At least two falls vs multimodal exercise",
        results["oregon"]["multimodal"]["recurrent"],
    ),
    ("Finland · gym, tai chi and recreation access", None),
    ("At least one fall vs usual activity", results["kuopio"]["any_fall"]),
    ("A fall-related fracture vs usual activity", results["kuopio"]["any_fracture"]),
]
for i, (label, effect) in enumerate(groups):
    y = len(groups) - 1 - i
    if effect is None:
        ax.text(
            -0.55,
            y,
            label,
            transform=ax.get_yaxis_transform(),
            ha="left",
            va="center",
            fontweight="bold",
            color="#224451",
        )
        continue
    lower, upper = effect["newcombe_95_per_100"]
    point = effect["fewer_per_100"]
    ax.errorbar(
        point,
        y,
        xerr=[[point - lower], [upper - point]],
        fmt="o",
        markersize=7,
        color="#14795d",
        capsize=4,
    )
    ax.text(
        -0.02,
        y,
        label,
        transform=ax.get_yaxis_transform(),
        ha="right",
        va="center",
        fontsize=10,
    )
ax.axvline(0, lw=1, color="#49565c", zorder=0)
ax.set_xlim(-7, 26)
ax.set_ylim(-0.5, 5.6)
ax.set_yticks([])
ax.spines[["left", "right", "top"]].set_visible(False)
ax.set_xticks([-5, 0, 5, 10, 15, 20, 25])
ax.grid(axis="x", alpha=0.14)
ax.set_xlabel("Fewer people with the outcome per 100 offered the program (95% CI)")
fig.text(
    0.05,
    0.91,
    "Falls and fractures after an exercise offer",
    fontsize=17,
    fontweight="bold",
)
fig.text(
    0.05,
    0.045,
    "Oregon followed adults at high fall risk for 24 weeks. Finland followed community-dwelling older women for two years.",
    fontsize=9,
)
fig.savefig(ROOT / "outcomes.png", dpi=150)
