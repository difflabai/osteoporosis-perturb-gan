"""Render or verify the event dates and one-year spine summaries."""

import argparse
import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from events import HERE


def render(write):
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.9, 4.25), layout="constrained")
    arms = ["6M", "9M", "OBS", "OBS-BP"]
    labels = ["6 months", "9 months", "Trigger-based", "Prior bisphosphonate"]
    for ax in [left, right]:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_yticks(range(4), labels)
        ax.set_ylim(3.6, -0.65)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="#d9dfe4", linewidth=0.7)
        ax.set_axisbelow(True)
    events = pd.concat(
        [pd.read_csv(HERE / f"{s}_events.csv") for s in ["source", "target"]]
    )
    left.axvspan(
        0, 6, color="#e8d8ac", alpha=0.65, lw=0, label="Model-selected windows"
    )
    left.axvspan(24, 30, color="#e8d8ac", alpha=0.65, lw=0)
    for i, arm in enumerate(arms):
        dates = events.query(
            "trigger == 'density' and status == 'repeat' and arm == @arm"
        ).month_from_baseline.to_numpy()
        counts = {}
        for date in dates:
            key = round(date, 1)
            count = counts.get(key, 0)
            counts[key] = count + 1
            ypos = i + (count - 0.5) * 0.22 if sum(np.round(dates, 1) == key) > 1 else i
            left.scatter(
                date,
                ypos,
                marker="s",
                s=41,
                facecolor="white",
                edgecolor="#164d70",
                lw=1.7,
                zorder=3,
            )
    left.set_title(
        "Repeat infusions triggered by density loss alone", loc="left", fontsize=11
    )
    left.axhline(1.5, linestyle=":", lw=0.85, color="#7a8890")
    left.set_xlim(-0.25, 30.25)
    left.set_xticks(range(0, 31, 6))
    left.set_xlabel("Months from common trial baseline")
    left.legend(
        loc="upper center", bbox_to_anchor=(0.5, -0.18), frameon=False, fontsize=9
    )
    bmd = (
        pd.read_csv(HERE / "swiss_bmd.csv")
        .query("month == 12 and site == 'Lumbar spine'")
        .set_index(["arm", "followup_clock"])
    )
    for clock, color, dy, marker, name in [
        ("first_infusion", "#808891", -0.13, "o", "Year after infusion"),
        ("common_baseline", "#106d74", 0.13, "s", "Year after baseline"),
    ]:
        for i, arm in enumerate(arms):
            row = bmd.loc[(arm, clock)]
            v = row["median"]
            right.errorbar(
                v,
                i + dy,
                xerr=[[v - row.q25], [row.q75 - v]],
                fmt=marker,
                color=color,
                markersize=5,
                capsize=3,
                label=name if i == 0 else None,
            )
    right.axvline(0, color="#899096", lw=0.8)
    right.set_title("One-year change in lumbar spine density", loc="left", fontsize=11)
    right.set_xlabel("Percent change, median and interquartile range")
    right.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=2,
        frameon=False,
        fontsize=9,
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=160, facecolor="white")
    plt.close(fig)
    path = HERE / "timing.png"
    if write:
        path.write_bytes(buf.getvalue())
    elif path.read_bytes() != buf.getvalue():
        raise ValueError("Figure changed")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    render(p.parse_args().write)
