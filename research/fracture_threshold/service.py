"""Check the age-specific recommendation rules and plot the held local contrasts."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, source, table
from score import intercept_weights


def check(cache, write):
    frame = (
        pd.read_excel(
            source(cache), usecols=["Age_Fx1", "Clas_Fx1", "Tlow", "BPorOther"]
        )
        .query("Age_Fx1>=50 and Clas_Fx1==0")
        .copy()
    )
    frame["age_band"] = np.where(frame.Age_Fx1 >= 60, "60+", "50–59")
    frame["score_tenth_upper"] = np.ceil((frame.Tlow * 10).round(6)) / 10
    bins = (
        frame[frame.Tlow.gt(-3.25) & frame.Tlow.le(-1.25)]
        .groupby(["age_band", "score_tenth_upper"])
        .BPorOther.agg(n="count", recommended="sum")
        .reset_index()
    )
    bins["proportion"] = bins.recommended / bins.n
    table("recommendation_bins.csv", bins, write)
    rng = np.random.default_rng(628114)
    rows = []
    for age, g in frame.groupby("age_band"):
        for cut in [-2.0, -2.5]:
            x = (g.Tlow - cut).round(6)
            arms = []
            for selected in [x.between(-0.25, 0), x.gt(0) & x.le(0.25)]:
                d = x[selected].to_numpy()
                y = g.loc[selected, "BPorOther"].to_numpy()
                target = intercept_weights(d, 0.25) @ y
                # Independent weighted least-squares calculation of each intercept.
                weights = np.sqrt(1 - np.abs(d) / 0.25)
                design = np.c_[np.ones(len(d)), d]
                coefficient = np.linalg.lstsq(
                    design * weights[:, None], y * weights, rcond=None
                )[0][0]
                np.testing.assert_allclose(target, coefficient, atol=1e-10)
                draws = []
                for _ in range(2000):
                    ix = rng.integers(len(d), size=len(d))
                    draws.append(intercept_weights(d[ix], 0.25) @ y[ix])
                arms.append((len(d), y.sum(), target, np.array(draws)))
            left, right = arms
            lo, hi = np.percentile(left[3] - right[3], [2.5, 97.5])
            rows.append(
                {
                    "age_band": age,
                    "cut": cut,
                    "lower_score_n": left[0],
                    "lower_score_recommended": left[1],
                    "higher_score_n": right[0],
                    "higher_score_recommended": right[1],
                    "jump": left[2] - right[2],
                    "lower": lo,
                    "upper": hi,
                }
            )
    table("age_thresholds.csv", rows, write)
    return bins


def plot(bins, path):
    from matplotlib import pyplot as plt

    fig, (left, right) = plt.subplots(1, 2, figsize=(10.0, 4.0), layout="constrained")
    for label, g in bins.groupby("age_band"):
        left.plot(
            g.score_tenth_upper - 0.05,
            100 * g.proportion,
            "o-",
            color={"50–59": "#ac5530", "60+": "#006d70"}[label],
            label=f"Age {label}",
            markersize=4,
        )
    for cut in [-2.0, -2.5]:
        left.axvline(cut, color="#555", ls=":", lw=1)
    left.set(
        xlabel="Lowest T-score (bins of 0.1)",
        ylabel="Oral bisphosphonate recommended (%)",
        title="How the service used bone density",
        ylim=(-4, 104),
    )
    left.legend(frameon=False)
    t = pd.read_csv(HERE / "threshold_contrasts.csv")
    t = (
        t[t.window == "primary"]
        .set_index("measure")
        .loc[["recommend", "fracture", "fracture_primary_3000"]]
    )
    y = [2, 1, 0]
    right.axvline(0, color="#666", ls=":", lw=1)
    right.hlines(y, 100 * t.lower, 100 * t.upper, color="#739296", lw=3)
    right.scatter(100 * t.jump, y, color="#006d70", zorder=2)
    right.set(
        yticks=y,
        yticklabels=["Recommendation", "Repeat fracture", "Fracture, ML-adjusted"],
        ylim=(-0.55, 2.55),
        xlabel="Eligible minus ineligible (per 100 people)",
        title="Estimated change at −2.0, age 60+",
    )
    for ax in [left, right]:
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(path, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--plot", type=Path)
    a = p.parse_args()
    bins = check(a.cache, a.write)
    if a.plot:
        plot(bins, a.plot)
