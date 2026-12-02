"""Plot ranks in each matched source/signature combination beside the untreated-control check."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from inference_panel import OUT


def main():
    ranking = pd.read_csv(OUT/"ranking.csv").set_index("name")
    cells = pd.read_csv(OUT/"by_context.csv").query("length == 'full' and signature != 'network'")
    columns = pd.MultiIndex.from_product([["day9","oc_like"],["paired","independent"]])
    table = cells.pivot(index="name",columns=["source","signature"],values="rank").loc[ranking.index, columns]
    fig, ax = plt.subplots(figsize=(8.2,6.2))
    ax.imshow(table, cmap="Blues_r", vmin=1, vmax=15, aspect="auto")
    ax.set_yticks(range(len(table)),table.index.str.capitalize())
    ax.set_xticks(range(4),["Day 9\nPaired","Day 9\nIndependent","OC-like\nPaired","OC-like\nIndependent"])
    ax.xaxis.tick_top()
    ax.tick_params(axis="both",length=0,pad=8)
    for i, name in enumerate(table.index):
        for j, rank in enumerate(table.loc[name]):
            ax.text(j,i,f"{rank:g}",va="center",ha="center",color="white" if rank<=7 else "#172b3c")
        wins = ranking.loc[name,"minimum_wins"]
        ax.text(4.15,i,f"{wins} / 8",va="center",ha="center",color="#172b3c")
    ax.text(4.15,-1.0,"Min. draws above\nuntreated",va="bottom",ha="center",fontsize=9)
    ax.axvline(1.5,color="white",lw=3)
    ax.set_xlim(-.5,4.75)
    ax.set_xlabel("Column labels give the input profile and the maturation signature. Rank 1 is highest.", labelpad=12)
    ax.spines[:].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT/"ranks.png",dpi=165,bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
