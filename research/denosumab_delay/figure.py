"""Plot published clinic timing and the separate UK fracture associations."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from forecast import ROOT


def draw():
    data = json.loads((ROOT / "clinical.json").read_text())
    scores = json.loads((ROOT / "results.json").read_text())["reported"]
    colorado = data["colorado"]
    fig, (timing, fracture) = plt.subplots(1, 2, figsize=(10.6, 4.4))
    fig.subplots_adjust(left=0.08, right=0.97, bottom=0.21, top=0.80, wspace=0.37)
    colors = ["#65748a", "#157267"]
    for i, (label, values) in enumerate(
        [
            (
                "Colorado",
                [
                    100 * e / n
                    for e, n in zip(
                        colorado["late"], colorado["intervals"], strict=True
                    )
                ],
            ),
            ("Pennsylvania", [100 * scores["baseline"], 100 * scores["observed"]]),
        ]
    ):
        timing.plot([0, 1], values, marker="o", lw=2, color=colors[i], label=label)
        for x, v in enumerate(values):
            timing.annotate(
                f"{v:.1f}%",
                (x, v),
                xytext=(0, 7),
                textcoords="offset points",
                ha="center",
                fontsize=9,
                color=colors[i],
            )
    timing.legend(loc="lower left", frameon=False, fontsize=9)
    timing.set(
        xticks=[0, 1],
        xticklabels=["Before", "After"],
        xlim=(-0.22, 1.22),
        ylim=(0, 29),
        ylabel="Late repeat doses (%)",
        title="Dose timing after clinic outreach",
    )
    from_study = data["uk"]["Vertebral fractures"]["difference"]
    for y, (point, lo, hi) in enumerate(from_study):
        fracture.errorbar(
            point,
            y,
            xerr=[[point - lo], [hi - point]],
            fmt="o",
            color="#225d72",
            capsize=4,
        )
        fracture.annotate(
            f"{point:g}",
            (point, y),
            xytext=(0, 9),
            textcoords="offset points",
            ha="center",
            fontsize=9,
        )
    fracture.axvline(0, color="#7d8991", ls="--", lw=1)
    fracture.set(
        yticks=[0, 1],
        yticklabels=["4–16 weeks late", ">16 weeks late"],
        ylim=(-0.65, 1.6),
        xlabel="Six-month excess per 1,000 versus on time",
        title="Vertebral fractures in the UK cohort",
    )
    for ax in (timing, fracture):
        ax.spines[["top", "right"]].set_visible(False)
        ax.title.set_fontsize(12)
        ax.tick_params(labelsize=9)
    fig.savefig(ROOT / "timing.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    draw()
