"""Show the workload of added monitoring and the observed trial effects."""

import argparse
from pathlib import Path

import matplotlib
import pandas as pd
from cohort import HERE

matplotlib.use("Agg")
from matplotlib import pyplot as plt

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    rules = (
        pd.read_csv(HERE / "thresholds.csv")
        .query('scope == "measured_only"')
        .set_index("rule")
    )
    fig, (screen, trial) = plt.subplots(
        1, 2, figsize=(10.8, 3.65), layout="constrained"
    )
    for ax in (screen, trial):
        ax.set_axisbelow(True)
        ax.grid(axis="x", alpha=0.2)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    screen.set_title("Who would receive extra monitoring?")
    labels = ["PTH >45", "PTH ≥121.05 or\nosteitis fibrosa", "PTH ≥121.05"]
    for i, key in enumerate(["pth_gt_45", "high_pth_or_osteitis", "pth_ge_121.05"]):
        r = rules.loc[key]
        screen.barh(
            i,
            r.tp,
            color="#215c72",
            height=0.47,
            label="Developed syndrome" if i == 0 else None,
        )
        screen.barh(
            i,
            r.fp,
            left=r.tp,
            color="#dae3e5",
            height=0.47,
            label="No recorded syndrome" if i == 0 else None,
        )
        screen.text(
            r.tp / 2,
            i,
            str(int(r.tp)),
            ha="center",
            va="center",
            color="white",
            fontweight="bold",
        )
        screen.text(r.flagged + 0.7, i, str(int(r.flagged)), va="center")
    screen.set(
        yticks=range(3),
        yticklabels=labels,
        xlim=(0, 48),
        xlabel="Flagged patients out of 75 with measured PTH",
    )
    screen.invert_yaxis()
    screen.legend(
        loc="upper left", bbox_to_anchor=(0, -0.22), frameon=False, fontsize=8, ncol=2
    )
    data = pd.read_csv(HERE / "treatment.csv").set_index("endpoint")
    for i, key in enumerate(
        ["symptomatic_hypocalcemia", "hbs_after_curative_surgery", "paresthesias"]
    ):
        r = data.loc[key]
        point, lo, hi = 100 * r.difference, 100 * r.lo, 100 * r.hi
        trial.errorbar(
            point,
            i,
            xerr=[[point - lo], [hi - point]],
            fmt="o",
            capsize=3,
            color=["#215c72", "#75452e", "#75452e"][i],
        )
    trial.axvline(0, color=".5", linewidth=1)
    trial.set(
        yticks=range(3),
        yticklabels=[
            "Calcitriol\nsymptomatic low calcium",
            "Zoledronic acid\nhungry bone syndrome",
            "Zoledronic acid\ntingling or numbness",
        ],
        xlim=(-70, 60),
        xlabel="Difference per 100 people (treated minus control)\nwith 95% intervals",
        title="What did the randomized trials change?",
    )
    trial.invert_yaxis()
    fig.savefig(args.output, dpi=160, facecolor="white")
