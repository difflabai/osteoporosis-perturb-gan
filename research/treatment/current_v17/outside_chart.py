"""A fracture forecast beside the measured risk and the simple estimate."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, INK, TEAL, Canvas

ROOT = Path(__file__).parent / "outside"
TITLE = "New spine fractures by year three"
HEIGHT = 483


def get(path):
    with (ROOT / path).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def table():
    rows = {r["model"]: r for r in get("translated.csv")}
    first = get("people.csv")[0]
    if first["measure"] != "New spine fracture" or [
        int(first[k]) for k in ("treated", "n", "control", "n0")
    ] != [10, 679, 26, 673]:
        raise ValueError("Check trial counts")
    if abs(
        float(rows["Observed on denosumab"]["treated_per100"]) - 1000 / 679
    ) > 1e-8 or any(
        abs(float(r["using_control_per100"]) - 2600 / 673) > 1e-8 for r in rows.values()
    ):
        raise ValueError("Check reference rate")
    out = [("Placebo", "X-rays", f"{2600 / 673:.2f}%")]
    for label, name in [
        ("ParticleGAN", "ParticleGAN"),
        ("Similar trials", "Similar trials"),
        ("X-rays", "Observed on denosumab"),
    ]:
        out.append(("Denosumab", label, f"{float(rows[name]['treated_per100']):.2f}%"))
    if [a[2] for a in out] != ["3.86%", "1.62%", "1.59%", "1.47%"]:
        raise ValueError("Check summary")
    return out


def render():
    t = table()
    c = Canvas(HEIGHT, TITLE, " ".join(f"{a}, {b}, {v}." for a, b, v in t))
    c.text(20, 34, "Men on hormone therapy for prostate cancer", 19, 700, TEAL)
    c.text(20, 73, TITLE, 27, 700)
    c.text(20, 106, "Share with a new fracture on X-ray", 20, 400, GRAY)
    for i, (a, b, v) in enumerate(t):
        y = 152 + 65 * i
        label = {
            "ParticleGAN": "Denosumab · our prediction",
            "Similar trials": "Denosumab · similar trials",
            "X-rays": a + " · observed",
        }[b]
        color = (INK, TEAL, GRAY, INK)[i]
        c.text(20, y, label, 20, 700, color)
        c.text(483, y, v, 21, 700, color, True)
        c.parts.append(
            f'<rect x="20" y="{y + 10}" width="500" height="14" rx="5" fill="#dbe5e9"/>'
        )
        c.parts.append(
            f'<rect x="20" y="{y + 10}" width="{float(v[:-1]) * 125:.2f}" height="14" rx="5" fill="{color}"/>'
        )
    c.rule(396)
    c.text(20, 431, "Both estimates came close.", 22, 700, TEAL)
    c.text(20, 462, "Both use the fracture rate seen on placebo.", 19)
    return c.finish()
