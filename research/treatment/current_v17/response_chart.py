"""Plot reported observations only. Preserve denominators and comparison groups."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, TEAL, Canvas

ROOT = Path(__file__).parent / "responders"


def records(name):
    with (ROOT / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def bar(c, x, y, w, color):
    if w > 0:
        c.parts.append(
            f'<rect x="{x:.2f}" y="{y - 15}" width="{w:.2f}" height="16" rx="4" fill="{color}"/>'
        )


TITLE = "One drug, two schedules"
HEIGHT = 502


def table():
    v = [t for t in records("outcomes") if t["trial"] == "NCT00541658"]
    if [a["index"] for a in v] != ["8", "45", "47"] or any(
        (t["left"], t["right"]) != ("35 mg After Breakfast", "5 mg Before Breakfast")
        for t in v
    ):
        raise ValueError("Check endpoints")
    out = []
    for i, (t, tag) in enumerate(
        zip(
            v,
            [
                "Gained density · year 1",
                "New fracture · year 1",
                "New fracture · year 2",
            ],
            strict=True,
        )
    ):

        def val(s, t=t, i=i):
            end = "%" if i == 0 else ""
            return f"{float(t[s + '_value']):g}{end} of {t[s + '_n']}"

        out.append((tag, val("left"), val("right")))
    if [r[1:] for r in out] != [
        ("87.4% of 261", "81.5% of 270"),
        ("2 of 261", "2 of 270"),
        ("2 of 265", "5 of 274"),
    ]:
        raise ValueError("Patient totals")
    return out


def render():
    t = table()
    c = Canvas(
        HEIGHT,
        TITLE,
        "Weekly and daily risedronate in turn. "
        + " ".join(a + ", " + b + ", " + d + "." for a, b, d in t),
    )
    c.text(20, 36, "Risedronate · spine scans", 25, 700)
    c.text(20, 77, "Who gained density at one year?", 23, 700)
    for i, (name, v, col) in enumerate(
        [("Weekly", t[0][1], TEAL), ("Daily", t[0][2], GRAY)]
    ):
        y = 122 + 39 * i
        c.text(20, y, name, 20, 700, col)
        bar(c, 117, y, 273, "#dbe5e9")
        bar(c, 117, y, 2.73 * float(v.split("%")[0]), col)
        c.text(461, y, v.split()[0], 22, 700, col, True)
    c.rule(190)
    c.text(20, 231, "Who had a new spine fracture?", 23, 700)
    c.text(20, 268, "Year", 20, 700, GRAY)
    c.text(228, 268, "Weekly", 20, 700, TEAL, True)
    c.text(431, 268, "Daily", 20, 700, GRAY, True)
    for i, (_, a, b) in enumerate(t[1:]):
        y = 316 + 69 * i
        c.text(20, y, str(i + 1), 23, 700)
        for x, val, col in [(228, a, TEAL), (431, b, GRAY)]:
            c.text(x, y, val, 21, 700, col, True)
            n = int(val.split()[0])
            for k in range(n):
                c.parts.append(
                    f'<circle cx="{x + 14 * k - 7 * (n - 1)}" cy="{y + 17}" r="5" fill="{col}"/>'
                )
    c.rule(429)
    c.text(20, 461, "Too few fractures to tell which schedule", 20, 400, GRAY)
    c.text(20, 486, "protected more women.", 20, 400, GRAY)
    return c.finish()
