"""Show observed scan yield and the workload of the frozen age-and-weight rule."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from data import HERE


def figure():
    val = pd.read_csv(HERE / "validation.csv")
    val = val[
        (val.scope == "all")
        & (val.threshold == 0.577)
        & (val.slots == val.participants // 4)
    ].set_index("method")
    dev = pd.read_csv(HERE / "development_cutoff.csv").iloc[0]
    test = (
        pd.read_csv(HERE / "cutoff_validation.csv")
        .query("scope=='all' and threshold==.577")
        .iloc[0]
    )
    fig, (a, b) = plt.subplots(
        1,
        2,
        figsize=(10, 3.6),
        layout="constrained",
        gridspec_kw={"width_ratios": [1, 1.2]},
    )
    rows = ["primary_prob_3000", "ridge_density", "logistic", "ost"]
    labels = [
        "ParticleGAN",
        "Density regression",
        "Logistic regression",
        "Age and weight",
    ]
    for i, key in enumerate(rows):
        count = val.loc[key, "selected_hits"]
        a.barh(i, count, color="#227477" if i == 0 else "#476686", height=0.56)
        a.text(count + 0.3, i, f"{count:.1f}", va="center", fontsize=9)
    a.set_yticks(np.arange(len(rows)), labels)
    a.set_xlim(0, max(val.loc[rows, "selected_hits"]) * 1.22)
    a.set_xlabel(f"Cases reached with {int(test.participants) // 4} early scans")
    a.set_title("Independent 2013–14 sample", loc="left", fontweight="bold")
    dev_case = dev.observed_selected / dev.observed_total
    positions = np.arange(2)
    b.bar(
        positions - 0.18,
        [dev.selected / dev.eligible, test.slots / test.participants],
        0.34,
        color="#476686",
        label="Women offered scans",
    )
    b.bar(
        positions + 0.18,
        [dev_case, test.coverage],
        0.34,
        color="#227477",
        label="Measured cases reached",
    )
    b.set_ylabel("Share (%)")
    b.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0", "25", "50", "75", "100"])
    b.set_ylim(0, 1.05)
    b.set_xticks(positions, ["2017–18\nDevelopment", "2013–14\nIndependent"])
    b.set_title(f"OST score ≤{int(test.cutoff)}", loc="left", fontweight="bold")
    b.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.20),
        ncols=2,
        fontsize=8,
        frameon=False,
    )
    for ax in (a, b):
        ax.spines[["right", "top"]].set_visible(False)
    fig.savefig(HERE / "scan_yield.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    figure()
