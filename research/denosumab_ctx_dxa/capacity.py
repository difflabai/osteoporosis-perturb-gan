"""Trace the number of reviewed scans needed for each yield in ReoLaus."""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import hypergeom
from score import endpoints, select
from source import HERE, table


def capacity(write):
    pred = pd.read_csv(HERE / "forecasts.csv", dtype={"seed": str})
    data = next(g for cohort, cut, g in endpoints(pred) if cohort == "full")
    methods = {
        "highest_ctx": ("Highest CTX", "#1c6257"),
        "primary": ("ParticleGAN", "#923e2b"),
        "random": ("Random priority", "#828285"),
    }
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    rows, corners = [], []
    for method, (label, color) in methods.items():
        g = data[
            (data.method == method)
            & (data.seed.isin(["ensemble", "fixed"]))
            & (data.updates.isin([0, 3000]))
        ]
        assert len(g) == 104
        x, y = g.score.to_numpy(), g.loss.to_numpy()
        ranks = g["rank"].to_numpy()
        captures = [0.0] + [select(x, k) @ y for k in range(1, 105)]
        rows.extend((method, k, c) for k, c in enumerate(captures))
        ax.plot(
            range(105),
            captures,
            label=label,
            color=color,
            lw=2.2,
            ls="--" if method == "random" else "-",
        )
        ax.scatter([26], [captures[26]], color=color, s=28, zorder=3)
        boundary = np.sort(x)[-26]
        top, tie = x > boundary, x == boundary
        available = 26 - top.sum()
        by_ctx = np.lexsort((-ranks, -x))[:26]
        lo, hi = hypergeom.interval(0.95, tie.sum(), y[tie].sum(), available)
        corners.append(
            (
                method,
                top.sum(),
                tie.sum(),
                y[tie].sum(),
                captures[26],
                y[top].sum() + lo,
                y[top].sum() + hi,
                y[by_ctx].sum(),
            )
        )
    ax.axvline(26, lw=1, color="#606264", alpha=0.6)
    ax.set(
        xlim=(0, 104),
        ylim=(0, 53),
        xlabel="Women prioritized for a follow-up scan (of 104)",
        ylabel="Spine bone losses identified (of 52)",
    )
    ax.set_xticks([0, 26, 52, 78, 104])
    ax.set_yticks([0, 13, 26, 39, 52])
    ax.legend(frameon=False, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.15)
    ax.set_title(
        "Scan priority after denosumab in the independent Swiss cohort",
        loc="left",
        fontsize=12,
        fontweight="bold",
        pad=12,
    )
    fig.tight_layout()
    if write:
        fig.savefig(HERE / "scan_capacity.png", dpi=175)
    plt.close(fig)
    table(
        pd.DataFrame(rows, columns=["method", "slots", "losses_captured"]),
        "capacity.csv",
        write,
    )
    table(
        pd.DataFrame(
            corners,
            columns=[
                "method",
                "above_boundary",
                "tied",
                "losses_in_tie",
                "expected_captured",
                "tie_break_low",
                "tie_break_high",
                "captured_if_high_ctx_breaks_ties",
            ],
        ),
        "ties.csv",
        write,
    )
    support = []
    for seed in [22, 251]:
        with np.load(HERE / "weights" / f"primary-{seed}.npz") as weights:
            for step in [750, 1500, 3000]:
                q = (
                    weights[f"draws_{step}"][:, 0].astype(float) * weights["sd"][0]
                    + weights["mean"][0]
                )
                support.append((seed, step, *np.quantile(q, [0, 0.25, 0.5, 0.75, 1])))
    table(
        pd.DataFrame(
            support, columns=["seed", "updates", "min", "q25", "median", "q75", "max"]
        ),
        "generated_rank_range.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    capacity(p.parse_args().write)
