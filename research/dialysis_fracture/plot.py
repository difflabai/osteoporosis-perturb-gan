"""Plot the six-month landmark fracture estimates and the held evidence supporting treatment selection."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from data import HERE


def plot(path):
    data = pd.read_csv(HERE / "risks.csv")
    q = data.loc[data.landmark_month.eq(6) & data.outcome.eq("fracture")]
    rows = pd.concat(
        [
            q.query('cohort=="all" and weights=="none"'),
            q.query('cohort=="all" and weights=="overlap" and censor_later_start==0'),
            q.query('cohort=="without_bmd"'),
            q.query('cohort=="all" and censor_later_start==1'),
        ]
    )
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(10.6, 4.5), gridspec_kw={"width_ratios": [1.25, 1]}
    )
    fig.subplots_adjust(left=0.155, right=0.985, top=0.77, bottom=0.24, wspace=0.44)
    labels = [
        "Unadjusted",
        "Overlap weighted",
        "Omit bone density",
        "Censor at later start",
    ]
    y = np.arange(4)
    est = rows.deferred_minus_started.to_numpy() * 100
    a.axvline(0, color="#8c959b", lw=1)
    a.errorbar(
        est,
        y,
        xerr=[est - rows.lo.to_numpy() * 100, rows.hi.to_numpy() * 100 - est],
        fmt="o",
        color="#19736a",
        capsize=4,
    )
    a.set_yticks(y, labels)
    a.invert_yaxis()
    a.set_xlabel("Deferred minus started (percentage points)")
    a.set_title("Three-year fracture risk difference", loc="left", fontsize=12)
    held = (
        pd.read_csv(HERE / "held_event_support.csv")
        .query('group=="held"')
        .sort_values("started")
    )
    no = held.n - held.unresolved - held.events
    b.barh(
        [0, 1],
        no,
        height=0.40,
        color="#bddbd6",
        label="No fracture documented through endpoint",
    )
    b.barh([0, 1], held.events, height=0.40, left=no, color="#924122", label="Fracture")
    b.barh(
        [0, 1],
        held.unresolved,
        height=0.40,
        left=no + held.events,
        color="#dcdde2",
        hatch="///",
        label="Follow-up ended early",
    )
    for j, r in enumerate(held.itertuples()):
        b.text(
            1, j - 0.26, f"{r.events} fractures, {r.unresolved} unresolved", fontsize=9
        )
    b.set_yticks([0, 1], ["Deferred", "Started"])
    b.set_ylim(1.55, -0.55)
    b.set_xlabel("Held patients")
    b.set_title("Observed outcomes in held patients", loc="left", fontsize=12)
    for ax in (a, b):
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.text(
        0.02,
        0.94,
        "Denosumab in patients receiving dialysis",
        fontsize=16,
        weight="bold",
    )
    fig.text(
        0.02,
        0.87,
        "Landmark at six months. Death before fracture is a competing outcome.",
        fontsize=10,
    )
    b.legend(loc="upper right", bbox_to_anchor=(1.03, -0.19), fontsize=8, frameon=False)
    fig.savefig(path, dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    plot(p.parse_args().output)
