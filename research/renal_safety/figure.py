"""Plot observed external cohort calcium risks and source-only forecasts."""

import argparse
from io import BytesIO

import matplotlib
import numpy as np
from scipy.stats import binomtest
from score import ROOT, read

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render():
    results = read("results")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True, layout="constrained")
    for ax, key, title, subtitle in zip(
        axes,
        ("japan", "block"),
        ("Japan after four weeks", "US after 16 weeks"),
        ("Below 8.5 mg/dL  ·  Taiwan-trained", "Below 8.0 mg/dL  ·  Japan-trained"),
        strict=True,
    ):
        data = results[key]
        counts = np.array(data["observed_counts"])
        totals = counts.sum(axis=1)
        events = counts[:, 1:].sum(axis=1)
        risk = events / totals
        ci = np.array(
            [
                binomtest(k, n).proportion_ci(method="wilson")
                for k, n in zip(events, totals)
            ]
        ).T
        x = np.arange(3)
        ax.errorbar(
            x - 0.13,
            100 * risk,
            yerr=100 * abs(ci - risk),
            fmt="o",
            color="#182a38",
            capsize=4,
            label="Observed (95% Wilson interval)",
            zorder=3,
        )
        for offset, method, marker, color, name in [
            (0, "primary", "s", "#bd4c26", "ParticleGAN primary"),
            (0.13, "raw", "^", "#21777a", "Source stratum rate"),
        ]:
            ax.scatter(
                x + offset,
                100 * np.array(data["scores"][method]["stratum_below_upper"]),
                color=color,
                marker=marker,
                s=42,
                label=name,
                zorder=3,
            )
        ax.set_xticks(
            x,
            [
                f"eGFR ≥30\n{k}/{n}"
                if i == 0
                else f"eGFR <30¹\n{k}/{n}"
                if i == 1
                else f"Dialysis\n{k}/{n}"
                for i, (k, n) in enumerate(zip(events, totals))
            ],
        )
        ax.set_xlim(-0.45, 2.45)
        ax.set_title(title + "\n" + subtitle, fontsize=12, loc="left")
        ax.grid(axis="y", alpha=0.25)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylim(-3, 100)
    axes[0].set_ylabel("Participants below calcium threshold (%)")
    axes[0].legend(loc="upper left", frameon=False, fontsize=8)
    fig.supxlabel(
        "¹ Without dialysis. Counts show observed events / participants.", fontsize=9
    )
    output = BytesIO()
    fig.savefig(output, format="png", dpi=150)
    plt.close(fig)
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    image = render()
    path = ROOT / "external_risks.png"
    if args.write:
        path.write_bytes(image)
    elif image != path.read_bytes():
        raise ValueError("Rendered figure differs from archive")
