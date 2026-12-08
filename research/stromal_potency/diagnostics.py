"""Measure synthetic input coverage and plot the held shortlists against histology."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from cohort import HERE, table, training

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def diagnostics(cache, write, plot):
    raw, _, _ = training(cache)
    held = pd.read_csv(HERE / "held_measurements.csv")
    metrics, finals = [], {}
    for seed in (22, 251):
        with (
            np.load(HERE / "weights" / f"primary-{seed}.npz") as a,
            np.load(HERE / "weights" / f"challenger-{seed}.npz") as b,
        ):
            assert set(a.files) == set(b.files)
            for key in a.files:
                np.testing.assert_array_equal(a[key], b[key])
            for step in (750, 1500, 3000):
                draws = a[f"draws_{step}"].astype(float) * a["sd"] + a["mean"]
                x = draws[:, 0]
                metrics.append(
                    {
                        "seed": seed,
                        "step": step,
                        "alp_min": x.min(),
                        "alp_max": x.max(),
                        "alp_sd_fraction_of_training": x.std() / raw[:, 0].std(),
                        "held_inside_draws": held.ALP.between(x.min(), x.max()).sum(),
                    }
                )
                if step == 3000:
                    finals[seed] = draws
    table("draw_coverage.csv", pd.DataFrame(metrics), write)
    if not plot:
        return
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 4.2), layout="constrained")
    ax.scatter(
        raw[:, 0] * 1e5,
        raw[:, 1],
        marker="o",
        facecolors="none",
        edgecolors="#64748b",
        label="34 training donors",
    )
    ax.scatter(
        held.ALP * 1e5, held.AZR, marker="o", color="#167362", label="8 held donors"
    )
    for seed, color in [(22, "#984425"), (251, "#a57512")]:
        a = finals[seed]
        ax.scatter(
            a[:, 0] * 1e5, a[:, 1], s=9, color=color, label=f"4,096 draws, seed {seed}"
        )
    ax.set(
        xlabel="Day-7 ALP (source units × 10⁵)",
        ylabel="Day-14 mineralization (AZR)",
        title="Synthetic draws cover a narrow ALP range",
        ylim=(-0.06, 1.85),
    )
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    held = held.sort_values("Quant_Implant").set_index("Donor")
    bx.barh(held.index, held.Quant_Implant, height=0.5, color="#b5c4ce")
    ranks = pd.read_csv(HERE / "early_ranks.csv")
    for name, marker, color, label, shift in [
        ("primary_3000", "X", "#984425", "ParticleGAN", 0.16),
        ("direct_ALP", "o", "#185e8c", "Direct ALP", 0),
        ("ITGA11", "^", "#167362", "ITGA11 (7 eligible)", -0.16),
    ]:
        donors = ranks.loc[ranks.method.eq(name) & ranks["rank"].le(3), "Donor"]
        i = held.index.get_indexer(donors)
        bx.scatter(
            held.Quant_Implant.iloc[i],
            i + shift,
            color=color,
            marker=marker,
            s=46,
            label=label,
        )
    bx.set(
        xlabel="Bone area / total implant area (%)",
        title="Three choices per method at eight weeks",
        xlim=(-0.6, 14),
    )
    bx.legend(frameon=False, fontsize=8, loc="lower right")
    for axis in (ax, bx):
        axis.spines[["top", "right"]].set_visible(False)
        axis.title.set_fontsize(11)
    fig.savefig(HERE / "donor_selection.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    diagnostics(args.cache, args.write, args.plot)
