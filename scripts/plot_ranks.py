"""Plot the primary screen and the second-cohort challenge from their recorded scores."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from cohorts import RESULTS

COLORS = {"losartan": "#006d77", "omeprazole": "#b45539", "zoledronic acid": "#365ba2",
          "telmisartan": "#78509b"}


def main():
    pilot = pd.read_csv(RESULTS / "drug_ranking.csv").set_index("name")
    challenge = pd.read_csv(RESULTS / "losartan_check" / "draws.csv").pivot(index="name", columns="seed", values="rank")
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.8, 6.4), gridspec_kw={"width_ratios":[1.25, 1]})
    for name, row in pilot.iterrows():
        y = row[["rank_seed_11", "rank_seed_29"]].astype(float).tolist()
        c = COLORS.get(name, "#808487")
        a.plot([0, 1], y, "-o", lw=1.9 if name in COLORS else 1, ms=3.5, color=c)
        a.text(-.04, y[0], name.capitalize(), ha="right", va="center", fontsize=8.5, color=c)
        a.text(1.04, y[1], name.capitalize(), ha="left", va="center", fontsize=8.5, color=c)
    a.set(xlim=(-.9, 2), ylim=(14.7, .3), xticks=[0,1], xticklabels=["Seed 11", "Seed 29"], yticks=[])
    a.set_title("Initial osteoclast screen", loc="left", fontsize=13, weight="bold", pad=12)
    for name, row in challenge.iterrows():
        b.plot(range(4), row, "-o", lw=1.9, ms=4.5, color=COLORS[name])
        b.text(3.1, row.iloc[-1], name.capitalize(), va="center", fontsize=9, color=COLORS[name])
    b.set(xlim=(-.2, 4.7), ylim=(4.4, .65), xticks=range(4), xticklabels=challenge.columns.astype(str),
          yticks=range(1,5), xlabel="Random seed", ylabel="Rank")
    b.set_title("Second osteoclast cohort", loc="left", fontsize=13, weight="bold", pad=12)
    b.grid(axis="y", alpha=.12)
    for ax in (a, b):
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(length=0, labelsize=9)
    fig.suptitle("How drug ranks changed across CellGemma runs", x=.045, y=.98, ha="left", fontsize=18, weight="bold")
    fig.text(.045, .91, "Rank 1 indicates the strongest predicted shift opposing the cohort’s osteoclast maturation signature.", fontsize=10)
    fig.subplots_adjust(top=.80, bottom=.12, left=.035, right=.98, wspace=.12)
    fig.savefig(RESULTS / "drug_ranks.png", dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
