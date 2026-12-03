"""Compare the whole-catalogue ordering with the four full-generation rankings."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from drug_catalog import OUT


def main():
    panel = pd.read_csv(OUT / "confirmation_panel.csv").set_index("id")
    cells = pd.read_csv(OUT / "confirmation_by_context.csv")
    columns = pd.MultiIndex.from_product([["day9", "oc_like"], ["paired", "independent"]])
    ranks = cells.pivot(index="id", columns=["source", "signature"], values="rank").loc[panel.index, columns]
    fig, ax = plt.subplots(figsize=(8.6, 6.7))
    ax.imshow(ranks, cmap="Blues_r", vmin=1, vmax=13, aspect="auto")
    ax.set_xlim(-1.35, 3.5)
    ax.set_xticks([-0.94, 0, 1, 2, 3],
                  ["Catalogue\nof 2,265", "Day 9\npaired", "Day 9\nindependent", "OC-like\npaired", "OC-like\nindependent"])
    ax.set_yticks(range(len(ranks)), panel.name.str.capitalize().str.replace("tc-99m", "Tc-99m", regex=False))
    ax.xaxis.tick_top()
    ax.tick_params(axis="both", length=0, pad=8, labelsize=10)
    for i, (ident, row) in enumerate(ranks.iterrows()):
        ax.text(-0.94, i, f"{panel.loc[ident, 'overall_rank']:,}", ha="center", va="center", color="#344556")
        for j, rank in enumerate(row):
            ax.text(j, i, f"{rank:g}", ha="center", va="center",
                    color="white" if rank <= 6 else "#132d44", weight="bold" if rank <= 3 else "normal")
    ax.axhline(5.5, color="#253e50", linewidth=2)
    ax.axvline(1.5, color="white", linewidth=2)
    ax.spines[:].set_visible(False)
    fig.suptitle("Drug ranks after generating longer RNA responses", x=0.04, y=0.975, ha="left", fontsize=15)
    fig.text(0.04, 0.045, "The first six drugs led the US-listed screen. The last six were chosen independently of score.\n"
             "Blue cells rank all twelve drugs within each setting. A rank of 1 is highest.", fontsize=10, color="#344556")
    fig.subplots_adjust(left=0.33, right=0.98, top=0.84, bottom=0.14)
    fig.savefig(OUT / "confirmation_ranks.png", dpi=170, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
