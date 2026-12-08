"""Plot the held-out workload and events reached alongside the randomized programme results."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from cohort import HERE
from forecast import PRIMARY


def main():
    scores = pd.read_csv(HERE / "policy_scores.csv").query("period=='all'")
    fractions = [0.1, 0.25, 0.5, 1.0]
    trial = pd.read_csv(HERE / "randomized_trial.csv").query(
        "endpoint=='falls_per_1000_resident_days' and adjustment=='full'"
    )
    trial = trial.set_index("days").loc[
        ["1-90 days", "91-180 days", "181-270 days", "271-360 days"]
    ]
    fig, (left, right) = plt.subplots(
        1,
        2,
        figsize=(10.6, 4.2),
        layout="constrained",
        gridspec_kw={"width_ratios": [1.2, 1]},
    )
    palette = {
        PRIMARY: "#007b78",
        "recent_count": "#b35818",
        "poisson": "#465679",
        "random": "#87919b",
    }
    labels = {
        PRIMARY: "ParticleGAN",
        "recent_count": "Most recent year",
        "poisson": "Poisson regression",
        "random": "Random order",
    }
    for method, color in palette.items():
        s = scores[scores.method == method].set_index("budget").loc[fractions]
        left.plot(
            s.slots / s.rows * 100,
            s.fall_events_share * 100,
            marker="o",
            ls=":" if method == "random" else "-",
            color=color,
            label=labels[method],
            lw=2,
            ms=5,
        )
    left.set(
        xlabel="Resident-year reviews brought forward (%)",
        ylabel="Next-year falls within those reviews (%)",
        xticks=[0, 25, 50, 75, 100],
        yticks=[0, 25, 50, 75, 100],
        xlim=(-2, 104),
        ylim=(-2, 104),
    )
    left.legend(frameon=False, fontsize=8, loc="lower right")
    right.axvline(1, color="#727f8a", ls="--", lw=1.3)
    for i, r in enumerate(trial.itertuples()):
        color = "#007b78" if i == 1 else "#465679"
        right.errorbar(
            r.estimate,
            i,
            xerr=[[r.estimate - r.low95], [r.high95 - r.estimate]],
            fmt="o",
            lw=2,
            color=color,
            ms=6,
            capsize=3,
        )
    right.set(
        yticks=range(4),
        yticklabels=["1–90", "91–180", "181–270", "271–360"],
        ylim=(3.55, -0.55),
        xlim=(0.4, 1.28),
        xlabel="Fall rate ratio, programme / usual care",
        ylabel="Days since randomization",
    )
    for ax, title in [
        (left, "Whose falls would early reviews reach?"),
        (right, "When did the programme reduce falls?"),
    ]:
        ax.set_title(
            title, loc="left", weight="bold", color="#243749", fontsize=11, pad=12
        )
        ax.spines[["right", "top"]].set_visible(False)
        ax.tick_params(length=0, labelsize=9, pad=5)
        ax.grid(axis="both", color="#dce1e5", lw=0.7)
        ax.set_axisbelow(True)
    fig.savefig(HERE / "falls_review.png", dpi=175)
    plt.close(fig)


if __name__ == "__main__":
    main()
