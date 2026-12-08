"""Show the number of workbook-labeled events reached at each review budget."""

import argparse
from io import BytesIO
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from cohort import HERE
from evaluate import allocation, inputs
from forecast import PRIMARY


def render(cache, write):
    held, scores = inputs(cache)
    y = held.event.to_numpy()
    fig, ax = plt.subplots(figsize=(7.1, 4.8), layout="constrained")
    k = np.arange(len(y) + 1)
    for method, label, color in [
        (PRIMARY, "ParticleGAN, density + strain", "#146486"),
        ("bmd_primary_3000", "ParticleGAN, density", "#7fa6b0"),
        ("bmd_logistic", "Logistic regression, density", "#a8592a"),
    ]:
        ax.plot(
            k,
            [allocation(scores[method], int(n)) @ y for n in k],
            color=color,
            linewidth=2,
            label=label,
        )
    ax.axvline(22, color="#62656d", ls=":", lw=1.2)
    selected = held.Ftot_BSI.ge(1.60)
    ax.scatter(
        [selected.sum()],
        [held.loc[selected, "event"].sum()],
        s=65,
        marker="D",
        color="#35313e",
        label="Belgian total-hip strain cutoff",
    )
    ax.set(
        xlim=(0, len(y)),
        ylim=(0, y.sum() + 1),
        xlabel="Early review slots among 87 reserved records",
        ylabel="Positive fracture labels reached",
    )
    ax.set_title(
        "How many later fracture labels did each ranking reach?",
        loc="left",
        fontsize=13,
    )
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    path = HERE / "review_capacity.png"
    if write:
        path.write_bytes(buf.getvalue())
    elif path.read_bytes() != buf.getvalue():
        raise AssertionError(path)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    render(a.cache, a.write)
