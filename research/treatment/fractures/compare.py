"""Reproduce the drug-level check against original vertebral fracture reports."""

import argparse
from io import BytesIO

import numpy as np
import pandas as pd
from PIL import Image

from graph import HERE, plt
from original import load, observations


def make():
    dev = (
        pd.read_csv(HERE / "model_evaluation.csv")
        .query("design=='primary' and endpoint=='vertebral' and layer=='full'")
        .set_index("model")
    )
    test = pd.read_csv(HERE / "original_summary.csv").query(
        "analysis=='model' and measure_of_effect=='odds_ratio'"
    )
    obs, _ = observations()
    points = load()["model"].merge(obs, on="trial").dropna(subset=["odds_ratio"])
    assert points.drug.tolist() == [
        "etidronic acid",
        "clodronic acid",
        "zoledronic acid",
    ]
    measures = [
        dev.mae,
        *[
            test[test.scope.eq(s)].set_index("model").mae
            for s in ["all", "without_rounded"]
        ],
    ]
    for k in ("hip_change", "hip_v17"):
        np.testing.assert_allclose(
            np.abs(np.log(points[k] / points.odds_ratio)).mean(),
            measures[1][k],
            atol=1e-7,
        )
    ink = "#142E3D"
    teal = "#006E66"
    rust = "#AD4528"
    grey = "#485E71"
    pale = "#D0DBDF"
    bg = "#FBFCFA"
    fig = plt.figure(figsize=(13.2, 7.7), facecolor=bg)

    def label(x, y, s, z=12, c=ink, b=False, ha="left"):
        fig.text(
            x,
            y,
            s,
            fontsize=z,
            color=c,
            weight="bold" if b else "normal",
            ha=ha,
            va="center",
        )

    def hline(y):
        fig.add_artist(
            plt.Line2D(
                [0.045, 0.955], [y, y], color=pale, lw=1.0, transform=fig.transFigure
            )
        )

    label(0.045, 0.94, "OSTEOPOROSIS     /     VERTEBRAL FRACTURES", 11, teal, True)
    label(
        0.045,
        0.87,
        "Can predicted bone-cell RNA improve fracture forecasts?",
        22,
        ink,
        True,
    )
    label(
        0.045,
        0.806,
        "Errors rose in development. The small follow-up gain depended almost entirely on clodronate.",
        12.7,
        grey,
    )
    hline(0.757)
    label(0.045, 0.703, "Average absolute log error", 14, ink, True)
    label(0.045, 0.651, "Lower is better. Each drug has equal weight.", 10.9, grey)
    label(0.547, 0.703, "The three follow-up trials", 14, ink, True)
    label(
        0.547, 0.651, "Odds ratio for a new vertebral fracture vs placebo", 10.9, grey
    )
    left = fig.add_axes([0.065, 0.332, 0.402, 0.263], facecolor=bg)
    right = fig.add_axes([0.675, 0.332, 0.274, 0.263], facecolor=bg)
    codes = [
        ("hip_change", "Density", teal, "o"),
        ("hip_v17", "Density + RNA", rust, "D"),
    ]
    for ax in [left, right]:
        ax.spines[:].set_visible(False)
        ax.set_yticks([])
        ax.tick_params(axis="x", colors=grey, length=0, pad=8, labelsize=10.5)
        ax.grid(axis="x", color=pale, lw=0.7)
        ax.set_axisbelow(True)
    left.set_xlim(0, 0.234)
    left.set_xticks([0, 0.05, 0.10, 0.15, 0.20])
    left.set_ylim(-0.46, 2.53)
    for i, (values, title) in enumerate(
        zip(
            measures,
            [
                "Development   ·   9 drugs",
                "Original reports   ·   3 drugs",
                "Excluding clodronate   ·   2 drugs",
            ],
            strict=True,
        )
    ):
        y = 2 - i
        left.text(
            0.001, y + 0.33, title, size=11, color=ink, weight="bold", va="center"
        )
        for j, (key, _, c, marker) in enumerate(codes):
            x = values[key]
            yy = y + 0.028 - j * 0.28
            left.plot([0.001, x], [yy, yy], lw=5, color=c, solid_capstyle="butt")
            left.text(
                x + 0.005,
                yy,
                f"{x:.4f}",
                va="center",
                color=c,
                size=10.4,
                weight="bold",
            )
    right.set_xlim(0.397, 0.616)
    right.set_xticks([0.40, 0.45, 0.50, 0.55, 0.60])
    right.set_ylim(-0.52, 2.52)
    for i, (r, title) in enumerate(
        zip(
            points.itertuples(),
            ["Etidronate", "Clodronate*", "Zoledronate"],
            strict=True,
        )
    ):
        y = 2 - i
        right.text(
            0.391,
            y,
            title,
            size=11,
            color=ink,
            va="center",
            ha="right",
            weight="bold",
            clip_on=False,
        )
        right.plot(
            [r.odds_ratio, max(r.hip_change, r.hip_v17)], [y, y], lw=2, color=pale
        )
        for key, _, c, marker in codes + [("odds_ratio", "Observed", ink, "|")]:
            val = getattr(r, key)
            if key == "odds_ratio":
                right.plot(val, y, marker=marker, markersize=22, mew=3, color=c)
                right.text(
                    val - 0.003,
                    y + 0.31,
                    f"{val:.3f}",
                    size=10,
                    weight="bold",
                    color=c,
                    va="center",
                    ha="right",
                )
            else:
                right.plot(val, y, marker=marker, markersize=8, color=c, zorder=5)
                right.text(
                    val,
                    y + (-0.30 if key == "hip_change" else 0.31),
                    f"{val:.3f}",
                    size=10,
                    weight="bold",
                    color=c,
                    va="center",
                    ha="center",
                )
    for x, (key, title, c, marker) in zip(
        [0.064, 0.222, 0.439],
        codes + [("odds_ratio", "Reported or derived from trial data", ink, "|")],
        strict=True,
    ):
        fig.add_artist(
            plt.Line2D(
                [x],
                [0.218],
                marker=marker,
                color=c,
                markersize=13 if marker == "|" else 8,
                mew=2,
                transform=fig.transFigure,
            )
        )
        label(x + 0.017, 0.218, title, 11.5, c, True)
    hline(0.172)
    label(
        0.045,
        0.131,
        "* Clodronate uses rounded percentages. Etidronate uses baseline denominators. Only these two drugs were new.",
        10.7,
        grey,
    )
    label(
        0.045,
        0.088,
        "Density sites and times vary. No pooled tiludronate estimate was available. These comparisons cannot select a patient’s treatment.",
        10.7,
        grey,
    )
    label(
        0.045,
        0.038,
        "DiffLab    /    SABRE, Watts, McCloskey and Reid    /    Retrospective analysis    /    Model forecasts frozen at fea00ae",
        9.6,
        grey,
    )
    out = BytesIO()
    fig.savefig(out, dpi=160, format="png")
    plt.close(fig)
    return out.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    data = make()
    path = HERE / "compare.png"
    if p.parse_args().write:
        path.write_bytes(data)
    else:
        np.testing.assert_array_equal(
            np.asarray(Image.open(path)), np.asarray(Image.open(BytesIO(data)))
        )
