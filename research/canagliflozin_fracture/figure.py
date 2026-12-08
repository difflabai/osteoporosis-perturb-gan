"""Draw fracture risk differences over time and clinical outcomes during CREDENCE."""

import argparse
from io import BytesIO

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from source import ROOT, read


def render():
    f, (left, right) = plt.subplots(
        1,
        2,
        figsize=(12, 4.4),
        layout="constrained",
        gridspec_kw={"width_ratios": [1, 1.08]},
    )
    curves = read("external_curves.csv")
    fc = read("locked_forecasts.csv")
    for name, colour in (("CREDENCE", "#146e66"), ("CANVAS-R", "#a64d20")):
        lookup = {
            (float(r["year"]), r["arm"]): float(r["risk"])
            for r in curves
            if r["trial"] == name
        }
        t = sorted({k[0] for k in lookup})
        left.plot(
            t,
            [1000 * (lookup[y, "active"] - lookup[y, "placebo"]) for y in t],
            "o-",
            label=name,
            color=colour,
        )
    src = [r for r in fc if r["method"] == "pointwise" and r["strategy"] == "100mg"]
    model = [
        r
        for r in fc
        if r["method"] == "primary"
        and r["strategy"] == "100mg"
        and r["updates"] == "3000"
        and r["repeat"] == "0"
        and r["seed"] == "mean"
    ]
    for rows, label, style in (
        (src, "CANVAS 100 mg", "#555d69"),
        (model, "Frozen model, 100 mg", "#69498b"),
    ):
        left.plot(
            [float(r["year"]) for r in rows],
            [1000 * (float(r["active"]) - float(r["placebo"])) for r in rows],
            "s--",
            label=label,
            color=style,
        )
    left.axhline(0, color="#888888", lw=1)
    left.set(
        title="First fracture over time",
        xlabel="Years from randomization",
        ylabel="Active minus placebo per 1,000 people",
    )
    left.legend(frameon=False, fontsize=9)
    endpoints = read("clinical_counts.csv")
    labels = [
        "Primary kidney / CV outcome",
        "Kidney failure",
        "Creatinine doubled",
        "CV death",
        "First fracture",
        "Ketoacidosis",
    ]
    indices = [0, 1, 2, 4, -2, -1]
    for i, j in enumerate(indices):
        r = endpoints[j]
        mid, lo, hi = [
            float(r[k])
            for k in ("active_minus_placebo_per_1000", "low_per_1000", "high_per_1000")
        ]
        # Report prevented events as positive in this panel.
        right.errorbar(
            -mid, i, xerr=[[hi - mid], [mid - lo]], fmt="o", capsize=3, color="#174369"
        )
    right.axvline(0, color="#888888", lw=1)
    right.set(
        yticks=range(len(indices)),
        yticklabels=labels,
        title="CREDENCE during trial follow-up",
        xlabel="Fewer people with the outcome per 1,000",
    )
    right.invert_yaxis()
    for ax in [left, right]:
        ax.spines[["top", "right"]].set_visible(False)
    out = BytesIO()
    f.savefig(out, format="png", dpi=145)
    plt.close(f)
    return out.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    path = ROOT / "fracture_and_kidney.png"
    data = render()
    if p.parse_args().write:
        path.write_bytes(data)
    else:
        assert data == path.read_bytes()
