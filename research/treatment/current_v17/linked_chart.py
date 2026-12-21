"""Render a trial comparison from forecasts saved before grading."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, OCHRE, TEAL, Canvas

ROOT = Path(__file__).parent / "linked"


def rows(name):
    with (ROOT / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def marker(c, x, y, value, kind):
    color = (GRAY, OCHRE, TEAL)[kind]
    shape = (
        f'<rect x="{x - 6:.1f}" y="{y - 6}" height="12" width="12" rx="2" fill="{color}"/>'
        if kind == 0
        else f'<path d="M{x:.1f},{y - 8}l8,8 -8,8 -8,-8z" fill="{color}"/>'
        if kind == 1
        else f'<circle cx="{x:.1f}" cy="{y}" r="7" fill="{color}"/>'
    )
    c.parts.append(shape)
    if value:
        c.text(473, y + 6, value, 18, 700, color, True)


def render():
    pair = rows("initial_choices")

    def choose(name, drug):
        (one,) = [r for r in pair if r["method"] == name and r["comparison"] == drug]
        return one

    tests = []
    for who, drug, when in [
        ("Women with severe osteoporosis", "risedronate", "2 years"),
        ("Adults taking steroids", "alendronate", "3 years"),
    ]:
        a = choose("v17_3000", drug)
        b = choose("fixv17_3000", drug)
        values = [
            float(a["forecast_or"]),
            float(b["forecast_or"]),
            float(a["observed_or"]),
        ]
        if not (0 < values[2] < values[1] < 0.8 and 0.998 < values[0] < 1):
            raise ValueError("Reread the comparison")
        tests.append((who, drug, when, values, float(a["benefit_per_100"])))
    title = "The fix broke two near ties"
    desc = (
        "Odds of a new spine fracture on teriparatide relative to each alternative. A value of one means a tie. "
        + " ".join(
            f"Against {drug}, the original model gave {v[0]:.3f}, the corrected forecast {v[1]:.2f} and the direct trial {v[2]:.2f}."
            for _, drug, _, v, _ in tests
        )
    )
    c = Canvas(582, title, desc)
    c.text(22, 36, title, 23, 700)
    c.text(22, 68, "Odds of a new spine fracture on teriparatide", 19)
    c.text(22, 95, "Lower favors teriparatide. Equal odds = 1.", 18, 400, GRAY)
    for i, (who, drug, when, v, benefit) in enumerate(tests):
        y = 134 + i * 205
        c.text(22, y, "vs " + drug + "  ·  " + when, 21, 700)
        c.text(22, y + 25, who, 17, 400, GRAY)
        c.parts.append(
            f'<path d="M417 {y + 42}v87" stroke="#8da4ad" stroke-dasharray="3 4" stroke-width="2"/>'
        )
        for j, (key, value) in enumerate(
            zip(["Original", "After the fix", "Trial result"], v, strict=True)
        ):
            top = y + 52 + 32 * j
            c.text(22, top + 6, key, 18, 700 if j == 2 else 400)
            c.parts.append(
                f'<path d="M163 {top}H417" stroke="#dce7eb" stroke-width="3"/>'
            )
            marker(
                c,
                163 + 254 * value,
                top,
                f"{value:.3f}" if j == 0 else f"{value:.2f}",
                j,
            )
        c.text(
            22,
            y + 153,
            f"{benefit:.1f} fewer of 100 scanned had a new fracture",
            18,
            700,
            TEAL,
        )
        c.rule(y + 173)
    c.text(22, 544, "A simple estimate picked the same drug twice.", 18, 700)
    c.text(22, 568, "Different trials. Some people missed scans.", 17, 400, GRAY)
    return c.finish()
