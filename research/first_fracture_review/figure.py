"""Plot the practical yield at one in four reviews or scans."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from cohort import HERE


def figure():
    fx = (
        pd.read_csv(HERE / "review_scores.csv")
        .query("group==3 and slots==151")
        .set_index("method")
    )
    dx = (
        pd.read_csv(HERE / "scan_scores.csv")
        .query("scope=='all' and slots==151 and threshold==.577")
        .set_index("method")
    )
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.6), layout="constrained")
    labels = {
        "primary_both_3000": "ParticleGAN",
        "cox": "Cox regression",
        "older_age": "Older age",
        "lower_bmi": "Lower BMI",
        "ost": "Age and weight",
    }
    for ax, data, methods, title, total in [
        (
            axes[0],
            fx,
            ["primary_both_3000", "lower_bmi", "cox", "older_age"],
            "Spain · first fractures",
            52,
        ),
        (
            axes[1],
            dx,
            ["primary_both_3000", "older_age", "lower_bmi", "ost"],
            "US · low femoral-neck density",
            59,
        ),
    ]:
        y = np.arange(len(methods))
        for i, m in enumerate(methods):
            val = data.loc[m, "selected_hits"]
            ax.barh(
                i,
                val,
                height=0.52,
                color="#246e72" if m == "primary_both_3000" else "#456684",
            )
            ax.text(val + 0.5, i, f"{val:.1f}", va="center", fontsize=10)
        ax.axvline(total / 4, ls=":", color="#895192", label="Random order")
        ax.set_yticks(y, [labels[m] for m in methods])
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
        ax.set_xlabel(f"Recorded cases reached (of {total})")
        ax.set_xlim(0, 39)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.suptitle(
        "What 151 early appointments reached among 604 women",
        fontsize=15,
        fontweight="bold",
    )
    fig.savefig(HERE / "review_yield.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    figure()
