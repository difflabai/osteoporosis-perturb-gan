"""Display the external walking forecasts and clinical subgroup contrasts."""

import argparse
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from study import ROOT, counts, load


def draw():
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1, 1.16]}
    )
    f = load("forecasts")
    t = load("trials")
    r = load("results")
    observed = counts(t["focus"]["60"])
    val = 100 * observed / observed.sum(axis=1, keepdims=True)
    for i, (ax, title) in enumerate(
        [
            (a, "Independent walking at 60 days"),
            (b, "Liberal minus restrictive strategy"),
        ]
    ):
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y" if i == 0 else "x", color="#dce1e4", lw=0.8)
        ax.set_axisbelow(True)
        ax.set_title(title, loc="left", pad=13, fontsize=12, fontweight="bold")
    for j, (label, color) in enumerate(
        [("Liberal", "#166c74"), ("Restrictive", "#ac5628")]
    ):
        a.bar(
            np.arange(3) + (j - 0.5) * 0.36,
            [100 * f["empirical"][j][0], 100 * f["primary_3000"][j][0], val[j, 0]],
            width=0.33,
            color=color,
            label=label,
        )
    a.set(
        xticks=np.arange(3),
        xticklabels=["Pilot\nfrequency", "ParticleGAN\nforecast", "FOCUS\nobserved"],
        ylim=(0, 80),
        ylabel="Alive and walking without human help (%)",
    )
    a.legend(frameon=False, loc="upper left", ncol=2, fontsize=9)
    rows = [
        ("FOCUS, death or walking dependence", r["focus_outcomes"]["60"]["composite"]),
        (
            "FOCUS, infarction with prior CAD",
            r["coronary"]["mi"]["effects"]["stratum_a"],
        ),
        (
            "FOCUS, infarction without prior CAD",
            r["coronary"]["mi"]["effects"]["stratum_b"],
        ),
        (
            "TRIFE, deaths in nursing homes",
            r["trife"]["death_90"]["effects"]["stratum_a"],
        ),
        (
            "TRIFE, deaths in sheltered housing",
            r["trife"]["death_90"]["effects"]["stratum_b"],
        ),
    ]
    b.axvline(0, color="#585f67", lw=1, ls="--")
    for y, (_label, v) in enumerate(rows):
        x = 100 * v["difference"]
        l, h = 100 * np.array(v["ci"])
        b.errorbar(x, y, xerr=[[x - l], [h - x]], fmt="o", color="#166c74", capsize=3)
    b.set(
        xlim=(-32, 29),
        yticks=range(5),
        yticklabels=[k for k, _ in rows],
        ylim=(4.5, -0.55),
        xlabel="Event risk difference (percentage points)",
    )
    b.tick_params(axis="y", labelsize=8.5)
    fig.subplots_adjust(left=0.065, right=0.985, bottom=0.22, top=0.89, wspace=0.85)
    fig.text(
        0.065,
        0.032,
        "Bars at right are 95% intervals. FOCUS measured infarction in hospital and function at 60 days. TRIFE measured death at 90 days.",
        fontsize=9,
        color="#464f56",
    )
    data = io.BytesIO()
    fig.savefig(data, format="png", dpi=145, facecolor="white")
    plt.close(fig)
    return data.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    path = ROOT / "outcomes.png"
    rendered = draw()
    if p.parse_args().write:
        path.write_bytes(rendered)
    else:
        with Image.open(io.BytesIO(rendered)) as actual, Image.open(path) as expected:
            np.testing.assert_array_equal(np.asarray(actual), np.asarray(expected))
