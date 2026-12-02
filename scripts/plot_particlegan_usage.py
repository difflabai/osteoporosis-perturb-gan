"""Development learning curves for the frozen ParticleGAN ablation and neural comparators."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import torch

from generator import energy
from long_generators import GROUPS, OUT as BASE, SEEDS
from particlegan_host import OUT, SAVES
from particlegan_readout import MODELS, sampler
from score_long import profiles


def main():
    torch.set_num_threads(1)
    arrays = profiles(json.loads((BASE / "transform.json").read_text()))
    curves = []
    for model in MODELS:
        for step in SAVES:
            for group in GROUPS:
                y = arrays["dev", group].to_numpy()
                for seed in SEEDS:
                    pred = sampler(model, group, seed, step)(512, 3000)
                    curves.append(dict(model=model, step=step, group=group, seed=seed, people=len(y),
                                       energy=energy(y,pred).mean()))
    df = pd.DataFrame(curves)
    df.to_csv(OUT / "development_curves.csv", index=False)
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.4, 4.4), gridspec_kw={"width_ratios":[1.2, 1]})
    labels = {"split_linear":"Original ParticleGAN","split_bounded":"Separate, bounded",
              "shared_linear":"Shared, linear","shared_bounded":"Shared, bounded",
              "energy_mlp":"Energy MLP","vae":"VAE"}
    colors = dict(zip(labels, ["#794877", "#aa612f", "#358a97", "#1a5466", "#326c41", "#626565"]))
    for key, block in df.groupby("model"):
        means = block.groupby("step").energy.mean()  # both development strata have 8 people
        ax.plot(means.index, means, color=colors[key], label=labels[key], marker="o",
                markersize=4, linestyle=":" if key in ("energy_mlp", "vae") else "-")
    ax.set(xscale="log", xlabel="Optimizer updates", ylabel="Mean donor energy score",
           title="Development donors during training")
    ax.set_xticks([300,1000,10000,40000], ["300","1k","10k","40k"])
    summary = pd.read_csv(OUT / "summary.csv").query("cohort == 'external'")
    for i, key in enumerate(labels):
        row = summary[summary.model.eq(key)].set_index("readout").energy
        right.plot([row.final, row.late_calibrated], [i, i], linewidth=1.3, color=colors[key])
        right.scatter(row.final, i, marker="o", s=52, facecolors="white", edgecolors=colors[key])
        right.scatter(row.late_calibrated, i, marker="s", s=32, color=colors[key])
    right.set(yticks=range(len(labels)), yticklabels=labels.values(), xlabel="Mean donor energy score",
              title="External donors after training")
    right.invert_yaxis()
    right.scatter([],[],edgecolors="#333",facecolors="white",label="Final network")
    right.scatter([],[],marker="s",color="#333",label="Late mixture + calibration")
    right.legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,-.21),fontsize=8,ncol=2)
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.21),fontsize=8,frameon=False,ncol=3)
    for axis in (ax, right):
        axis.spines[["top","right"]].set_visible(False)
        axis.grid(axis="x" if axis is right else "y",alpha=.15)
    fig.tight_layout(w_pad=2.4)
    fig.savefig(OUT / "comparison.png", dpi=170, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
