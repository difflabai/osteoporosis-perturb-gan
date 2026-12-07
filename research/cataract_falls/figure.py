"""Draw randomized clinical differences and observational fall rates."""

import json

import matplotlib.pyplot as plt
from forecast import ROOT


def draw():
    r = json.loads((ROOT / "results.json").read_text())
    c = json.loads((ROOT / "cohort.json").read_text())
    fig, (ax, bx) = plt.subplots(
        1,
        2,
        figsize=(10.0, 4.1),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.13, 1]},
    )
    for name, col, off, label in [
        ("first_eye", "#146772", -0.11, "First eye"),
        ("second_eye", "#bd5419", 0.11, "Second eye"),
    ]:
        for j, endpoint in enumerate(["fracture", "recurrent", "any_fall"]):
            row = r["uk_comparisons"][name][endpoint]
            v = 100 * row["difference"]
            lo, hi = [100 * z for z in row["ci95"]]
            ax.errorbar(
                v,
                j + off,
                xerr=[[v - lo], [hi - v]],
                fmt="o",
                capsize=3,
                color=col,
                label=label if j == 0 else None,
            )
    ax.set(
        yticks=[0, 1, 2],
        yticklabels=["Any fracture", "Two or more falls", "Any fall"],
        xlabel="Additional people per 100 assigned early surgery",
        title="UK randomized trials",
    )
    ax.axvline(0, ls=":", color="#666")
    ax.set_ylim(2.55, -0.55)
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    for name, delta, col, label in [
        ("annual_adjusted", -0.055, "#146772", "All available"),
        ("complete_subset_adjusted", 0.055, "#bd5419", "All visits completed"),
    ]:
        year = c[name]
        x = [i + delta for i in range(3)]
        bx.errorbar(
            x,
            [z[0] for z in year],
            yerr=[[z[0] - z[1] for z in year], [z[2] - z[0] for z in year]],
            fmt="o-",
            capsize=3,
            color=col,
            label=label,
        )
    bx.set(
        xticks=[0, 1, 2],
        xticklabels=["Before\nsurgery", "After\nfirst eye", "After\nsecond eye"],
        ylabel="Adjusted falls per person-year",
        title="Australian observational cohort",
        xlim=(-0.3, 2.3),
        ylim=(0, 1.55),
    )
    bx.legend(frameon=False, fontsize=9, loc="upper right")
    for a in [ax, bx]:
        a.grid(axis="x" if a is ax else "y", lw=0.55, color="#ddd")
        a.spines[["right", "top"]].set_visible(False)
    fig.savefig(ROOT / "outcomes.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    draw()
