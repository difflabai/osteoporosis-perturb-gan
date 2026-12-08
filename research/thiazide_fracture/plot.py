"""Plot measured fracture risks and the locked forecasts for the late difference."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def main():
    observed = [r for r in read("curve_outcomes.csv") if r["cohort"] == "randomized"]
    forecasts = read("late_forecasts.csv")
    fig, (risk, gap) = plt.subplots(1, 2, figsize=(10.8, 4.25), layout="constrained")
    colors = ["#226651", "#a24b23", "#32477e"]
    years = [float(r["year"]) for r in observed]
    for arm, label, color in zip(
        ("chlorthalidone", "amlodipine_or_lisinopril"),
        ("Chlorthalidone", "Amlodipine or lisinopril"),
        colors[:2],
        strict=True,
    ):
        risk.plot(
            years,
            [float(r[arm]) * 1000 for r in observed],
            label=label,
            color=color,
            lw=2.6,
        )
    risk.set(
        title="Hospitalized hip or pelvic fracture",
        ylabel="Cumulative risk per 1,000",
        xlabel="Years from randomization",
        xlim=(0, 5.1),
        ylim=(0, 18),
    )
    risk.legend(frameon=False, loc="upper left")
    late = [r for r in observed if float(r["year"]) in (2.5, 3, 4, 5)]
    x = [float(r["year"]) for r in late]
    y = [float(r["prevented_per_1000"]) for r in late]
    gap.plot(x, y, color="#272727", lw=2.6, marker="o", label="Observed")
    for method, label, color, style in [
        ("last_four", "Previous four quarters", colors[0], "--"),
        ("primary", "ParticleGAN", colors[2], ":"),
    ]:
        rows = [
            r
            for r in forecasts
            if r["method"] == method
            and r["step"] in ("0", "3000")
            and r["draw_repeat"] == "0"
            and r["seed"] in ("na", "mean")
        ]
        gap.plot(
            x,
            [y[0], *[float(r["prevented_per_1000"]) for r in rows]],
            color=color,
            ls=style,
            lw=2.6,
            marker="o",
            label=label,
        )
    gap.set(
        title="Difference favoring chlorthalidone",
        ylabel="Fewer hospitalizations per 1,000",
        xlabel="Years from randomization",
        xticks=x,
        ylim=(0, 3.7),
    )
    gap.legend(frameon=False, loc="upper left")
    for ax in (risk, gap):
        ax.spines[["right", "top"]].set_visible(False)
        ax.grid(axis="y", alpha=0.2)
    fig.savefig(ROOT / "fractures.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
