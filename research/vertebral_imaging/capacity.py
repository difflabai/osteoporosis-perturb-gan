"""Describe how the imaging workload changes when more observed cases must be reached."""

import argparse
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from inputs import HERE, readings, save
from priorities import BASE, PRIMARY, allocation


def slots_for_fraction(groups, counts, outcomes):
    # Within a score tie the expected case yield increases linearly with capacity.
    cases = np.bincount(groups, weights=counts * outcomes)
    required = int(np.ceil(0.8 * cases.sum()))
    if required == 0:
        return 0
    group = np.searchsorted(np.cumsum(cases), required)
    sizes = np.bincount(groups, weights=counts)
    take = (required - cases[:group].sum()) * sizes[group] / cases[group]
    return int(sizes[:group].sum() + np.ceil(take - 1e-9))


def workload_comparison(f, ids, y):
    n = len(ids)
    methods = ["age", "hip_frax", "real_kde", PRIMARY]
    groups = [
        np.unique(
            -f[f.method == method].set_index("SEQN").loc[ids, "score"].to_numpy(),
            return_inverse=True,
        )[1]
        for method in methods
    ]
    estimates = np.array([slots_for_fraction(g, np.ones(n, int), y) for g in groups])
    rng = np.random.default_rng(12805)
    delta = []
    for _ in range(3000):
        count = np.bincount(rng.integers(n, size=n), minlength=n)
        slots = np.array([slots_for_fraction(g, count, y) for g in groups])
        delta.append(slots[:-1] - slots[-1])
    ci = np.quantile(delta, [0.025, 0.975], axis=0)
    return pd.DataFrame(
        {
            "comparator": methods[:-1],
            "slots_saved_by_model": estimates[:-1] - estimates[-1],
            "low": ci[0],
            "high": ci[1],
        }
    )


def capacity(cache, write):
    f = pd.read_csv(HERE / "priorities.csv")
    ids = f.loc[f.method == PRIMARY, "SEQN"]
    images = readings(cache, ids)
    y = images.positive.to_numpy()
    severe = images.max_observed_grade.eq(3).to_numpy()
    n = len(ids)
    rows = []
    fig, ax = plt.subplots(figsize=(8.6, 4.7))
    styles = {
        "age": ("Age", "#5b628b"),
        "hip_frax": ("Hip FRAX", "#40877d"),
        "real_kde": ("Measured profiles", "#ad722b"),
        PRIMARY: ("ParticleGAN", "#9e3247"),
    }
    ax.plot([0, n], [0, y.sum()], ls=":", color="#777", label="Random order", lw=1.3)
    for method in [*BASE, PRIMARY]:
        score = f.loc[f.method == method].set_index("SEQN").loc[ids, "score"]
        counts = np.array(
            [
                (allocation(score, k) @ np.column_stack((y, severe)))
                for k in range(1, n + 1)
            ]
        )
        for outcome, j in [("all_confirmed", 0), ("severe", 1)]:
            for share in (0.5, 0.8, 1.0):
                goal = int(np.ceil(share * counts[-1, j] - 1e-8))
                slots = np.flatnonzero(counts[:, j] >= goal - 1e-8)[0] + 1
                rows.append(
                    {
                        "method": method,
                        "outcome": outcome,
                        "target_fraction": share,
                        "target_count": goal,
                        "slots": slots,
                    }
                )
        if method in styles:
            label, color = styles[method]
            ax.plot(
                np.arange(n + 1), np.r_[0, counts[:, 0]], label=label, color=color, lw=2
            )
    save(pd.DataFrame(rows), "workload.csv", write)
    save(workload_comparison(f, ids, y), "workload_uncertainty.csv", write)
    ax.axvline(n // 4, color="#9e9e9e", lw=0.9, ls="--")
    ax.annotate(
        f"{n // 4} slots",
        (n // 4, 0),
        xytext=(4, 4),
        textcoords="offset points",
        color="#444",
    )
    ax.set(
        xlabel="Women prioritized for lateral imaging",
        ylabel="Confirmed cases reached",
        xlim=(0, n),
        ylim=(0, y.sum() + 1),
    )
    ax.set_yticks([0, 5, 10, 15, 20, int(y.sum())])
    ax.legend(frameon=False, loc="lower right")
    ax.grid(axis="y", alpha=0.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=145)
    plt.close(fig)
    path = HERE / "imaging_workload.png"
    if write:
        path.write_bytes(buf.getvalue())
    elif path.read_bytes() != buf.getvalue():
        raise ValueError("Workload figure differs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    capacity(a.cache, a.write)
