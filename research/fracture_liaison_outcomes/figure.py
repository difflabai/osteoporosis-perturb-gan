"""Plot published function and sensitivity to missing survivor assessments."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cohort import HERE


def render():
    trial = pd.read_csv(HERE / "trial_function.csv")
    data = pd.read_csv(HERE / "missingness.csv")
    d = data[
        (data.missing_service_survivors == data.missing_control_survivors)
        & (data.missing_service_survivors <= 10)
    ]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.1), layout="constrained")
    navy, rust = "#22577a", "#ae5129"
    for arm, label, color in [
        ("service", "Digital liaison service", rust),
        ("control", "Usual care", navy),
    ]:
        left.plot(range(5), trial[arm], "o-", color=color, label=label, lw=2)
    left.set(
        ylim=(0, 100),
        ylabel="Mean Barthel Index (0–100)",
        xticks=np.arange(5),
        xticklabels=[
            "Before\nfracture",
            "Hospital\ndischarge",
            "3 mo",
            "6 mo",
            "12 mo",
        ],
    )
    left.set_title("Reported daily function", loc="left", weight="bold")
    left.legend(frameon=False, loc="lower right")
    x = d.missing_service_survivors.to_numpy()
    lower, upper = d.gap_min.to_numpy(), d.gap_max.to_numpy()
    right.fill_between(x, lower, upper, color="#d1dfe4")
    right.plot(x, lower, color=navy)
    right.plot(x, upper, color=navy)
    right.axhline(0, color="0.4", lw=1, ls="--")
    right.scatter(0, lower[0], color=rust, zorder=5)
    right.annotate(
        "+8.2 if every survivor assessed",
        (0, lower[0]),
        xytext=(0.4, 20),
        arrowprops={"arrowstyle": "-", "color": rust},
        fontsize=9,
    )
    right.set(
        xlabel="Survivors with unknown score in each arm",
        ylabel="Service minus usual care (Barthel points)",
        ylim=(-14, 26),
        xlim=(-0.25, 10.25),
    )
    right.set_title("Range when deaths score zero", loc="left", weight="bold")
    for ax in (left, right):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.18)
        ax.set_axisbelow(True)
    output = BytesIO()
    fig.savefig(output, format="png", dpi=150)
    plt.close(fig)
    return output.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "functional_outcomes.png"
    content = render()
    if args.write:
        path.write_bytes(content)
    elif path.read_bytes() != content:
        raise ValueError("Figure differs")
