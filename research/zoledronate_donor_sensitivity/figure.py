"""Show the held-out range decisions and the measured high-dose example."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from curves import predict_curve
from forecast import HERE


def draw():
    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "font.family": "DejaVu Sans",
        }
    )
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.4, 4.4), layout="constrained")
    data = pd.read_csv(HERE / "donor_decisions.csv").query("method=='primary'").copy()
    for mask, label, color, marker in [
        (~data.omit, "Keep higher range", "#516772", "o"),
        (data.omit & ~data.miss, "Omit higher range", "#61a7a1", "s"),
        (data.miss, "Omission misses midpoint", "#a43137", "X"),
    ]:
        d = data[mask]
        left.scatter(
            d.baseline_eroded_pct,
            d.ic50_um,
            s=36,
            color=color,
            label=f"{label} ({len(d)})",
            marker=marker,
            edgecolor="white",
            linewidth=0.45,
            zorder=3,
        )
    left.axhline(1, color="#6f7378", lw=1, ls="--")
    left.set(
        yscale="log",
        ylim=(0.035, 38),
        xlim=(-0.3, 20),
        xlabel="Untreated eroded surface (%)",
        ylabel="Zoledronate IC50 on coated bone (µM)",
        title="Held-out predictions for 46 donors",
    )
    left.legend(loc="upper left", fontsize=8, frameon=False)
    d = pd.read_csv(HERE / "example_measurements.csv").query("donor_example==3")
    params = (
        pd.read_csv(HERE / "example_errors.csv")
        .query("donor_example==3")
        .set_index("method")
    )
    c = np.geomspace(0.025, 100, 250)
    for method, label, color, style in [
        ("through_1uM", "Fit through 1 µM", "#a43137", "--"),
        ("full_curve", "Fit across all doses", "#516772", "-"),
    ]:
        row = params.loc[method]
        y = predict_curve(
            c, d.vehicle_eroded_pct.iloc[0], row.plateau_pct, np.log10(row.ic50_um)
        )
        right.plot(c, y, color=color, linestyle=style, label=label)
    right.scatter(
        d.coating_um,
        d.eroded_pct,
        color="#163f49",
        s=28,
        label="Measured means",
        zorder=3,
    )
    right.axvline(1, ls=":", lw=1, color="#888")
    right.set(
        xscale="log",
        ylim=(-0.3, 11.5),
        xlabel="Zoledronate coating concentration (µM)",
        ylabel="Eroded bone surface (%)",
        title="High-dose response in donor example 3",
    )
    right.legend(loc="lower left", fontsize=8, frameon=False)
    for ax in (left, right):
        ax.grid(axis="y", color="#e1e3e4", lw=0.55)
    fig.savefig(HERE / "zoledronate_range.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    draw()
