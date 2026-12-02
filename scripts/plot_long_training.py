"""Plot donor-held-out errors at every saved duration."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from long_generators import OUT, STEPS
from long_supervised import PROFILE_STEPS


def main():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.8, 4.6), layout="constrained")
    curve = pd.read_csv(OUT / "learning_curves.csv").query("cohort == 'dev'")
    families = [("particlegan", "ParticleGAN", "#a74f35"), ("vae", "Variational autoencoder", "#296e94"),
                ("energy_mlp", "Energy-trained MLP", "#176f55")]
    for key, label, color in families:
        data = curve[curve.family.eq(key)].sort_values("step")
        a.plot(data.step, data.energy, marker="o", ms=4, color=color, label=label)
    a.set(ylabel="Energy score", title="BMD profile generation", xticks=list(STEPS))
    day = pd.read_csv(OUT / "maturation/summary.csv")
    for key, label, color in [("tanh", "Hidden-layer network", "#835791"), ("linear", "Linear network", "#545c64")]:
        data = day[day.family.eq(key)].sort_values("step")
        b.plot(data.step, data.dev_mse, marker="o", ms=4, color=color, label=label)
    b.set(ylabel="Mean squared error", title="Osteoclast expression by day")
    for ax, ticks in [(a, STEPS), (b, PROFILE_STEPS)]:
        ax.set_xscale("log")
        ax.set_xticks(ticks, [str(t) if t < 1000 else f"{t//1000}k" for t in ticks], rotation=24)
        ax.set_xlabel("Optimizer updates")
        ax.grid(axis="y", alpha=.2)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, fontsize=9)
    fig.suptitle("Prediction error on held-out donors across training", fontsize=14)
    fig.savefig(OUT / "learning_curves.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
