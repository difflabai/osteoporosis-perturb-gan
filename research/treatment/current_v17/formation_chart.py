"""Display the pre-specified broad score and both six-gene controls on identical pairs."""

import csv
import hashlib
import json
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

HERE = Path(__file__).resolve().parent
P = HERE / "formation"
RANKS = (
    ("broad", "All · ParticleGAN", OCHRE),
    ("direct", "6 · Measured", GRAY),
    ("generated", "6 · ParticleGAN", TEAL),
)


def rows():
    path = P / "coverage/metrics.csv"
    decision = json.loads((path.parent / "decision.json").read_text())
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != decision["archive"]["formation/coverage/metrics.csv"]
    ):
        raise ValueError("Changed biopsy scores")
    with path.open(newline="", encoding="utf8") as f:
        data = [
            r
            for r in csv.DictReader(f)
            if r["scale"] == "original" and r["omit"] == "none"
        ]
    out = []
    for key, treat, ctrl in [("centrifuged", 15, 15), ("estradiol", 20, 19)]:
        for method, label, color in RANKS:
            (r,) = [
                row
                for row in data
                if row["comparison"] == key and row["method"] == method
            ]
            a, b = map(int, (r["treated"], r["control"]))
            x, lo, hi = map(float, (r["fraction"], r["low"], r["high"]))
            if (
                (a, b) != (treat, ctrl)
                or a * b != int(r["pairs"])
                or int(r["matches"]) / (a * b) != x
                or not 0 <= lo <= x <= hi <= 1
            ):
                raise ValueError("Wrong pairs")
            out.append((r["drug"].capitalize(), label, color, x, lo, hi, a, b))
    return out


def render():
    data = rows()
    title = "Can the model pick up a shift in bone formation?"
    desc = (
        "Share of pairs in the expected order. "
        + ". ".join(f"{d}, {k}, {100 * x:.0f} percent" for d, k, _, x, *_ in data)
        + ". Lines show uncertainty. Each woman contributes to many comparisons."
    )
    c = Canvas(572, title, desc)
    c.text(20, 33, "Bone biopsies · two studies", 19, 700, TEAL)
    c.text(20, 68, "Pairs in the expected order", 28, 700)
    c.text(20, 99, "We compared each woman on the drug with", 19, 400, GRAY)
    c.text(20, 124, "each woman in the control group.", 19, 400, GRAY)
    left = 210
    width = 233
    for i, (d, label, color, x, lo, hi, a, b) in enumerate(data):
        top = 169 + (i // 3) * 169
        if i % 3 == 0:
            c.text(20, top, d, 21, 700)
            c.text(209, top, f"{a} treated · {b} controls", 18, 400, GRAY)
            c.rule(top + 12)
            for f in (0, 0.5, 1):
                x0 = left + f * width
                col = "#97aab5" if f == 0.5 else "#d8e4ea"
                c.parts.append(
                    f'<path d="M{x0} {top + 22}v105" stroke="{col}" stroke-dasharray="4 3" stroke-width="1.5"/>'
                )
                if i == 3:
                    c.text(x0, top + 149, f"{100 * f:.0f}%", 16, 400, GRAY, True)
        y = top + 40 + 37 * (i % 3)
        c.text(20, y + 6, label, 19, 600, INK)
        c.parts.append(
            f'<path d="M{left + lo * width:.2f} {y}H{left + hi * width:.2f}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>'
        )
        c.parts.append(
            f'<circle cx="{left + x * width:.2f}" cy="{y}" r="7.5" fill="{color}"/>'
        )
        c.text(466, y + 7, f"{100 * x:.0f}%", 21, 700, color)
    c.rule(502)
    c.text(20, 528, "All shared genes or six markers · 50% is chance.", 18, 400, GRAY)
    c.text(
        20, 553, "Lines show 95% intervals. People appear in many pairs.", 17, 400, GRAY
    )
    return c.finish()
