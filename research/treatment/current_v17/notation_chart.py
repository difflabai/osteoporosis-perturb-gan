"""Which choices survive a change in chemical notation?"""

import csv
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

P = Path(__file__).parent / "notation"
LABELS = {
    "phylloquinone": "Vitamin K1",
    "odanacatib": "Odanacatib",
    "zoledronic_acid": "Zoledronic acid",
    "risedronate": "Risedronate",
}
COLUMNS = ["original", "A", "B", "all", "without_original"]


def rows():
    with (P / "ranges.csv").open(encoding="utf8", newline="") as f:
        data = [
            (LABELS[q["drug"]], [int(q[k]) for k in COLUMNS])
            for q in csv.DictReader(f)
            if q["panel"] == "daily"
            and q["rule"] == "balanced_generated"
            and q["matched"] == "True"
        ]
    if len(data) != 4 or any(
        sorted(r) != [1, 2, 3, 4] for r in zip(*(v for _, v in data), strict=True)
    ):
        raise ValueError("Check orders")
    return sorted(data, key=lambda a: a[1][0])


def render():
    data = rows()
    title = "Same four drugs, different picks"
    alt = (
        "Rank for each drug when its structure was written in the standard form, then two alternative ways, then averaging predictions from all three or from the rewrites only. The top two make the list. "
        + " ".join(n + " " + ", ".join(map(str, v)) + "." for n, v in data)
    )
    c = Canvas(489, title, alt)
    c.text(20, 34, "Osteoporosis   /   Testing our predictions", 20, 700, TEAL)
    c.text(20, 78, title, 28, 700)
    c.text(20, 113, "We would select the top two in each column.", 20, 400, GRAY)
    c.text(20, 155, "Ranks", 18, 700, GRAY)
    centers = [219, 291, 351, 421, 492]
    for x, a, b in zip(
        centers,
        ["Usual", "Text", "Text", "Mean", "Mean"],
        ["text", "A", "B", "of 3", "A + B"],
        strict=True,
    ):
        c.text(x, 149, a, 17, 600, GRAY, True)
        c.text(x, 171, b, 17, 600, GRAY, True)
    c.rule(184)
    for j, (label, ranks) in enumerate(data):
        top = 216 + 48 * j
        c.text(20, top + 4, label, 19, 700, INK)
        for x, r in zip(centers, ranks, strict=True):
            if r <= 2:
                c.parts.append(
                    f'<rect x="{x - 24}" y="{top - 23}" width="48" height="37" rx="6" fill="#075750"/>'
                )
            c.text(x, top + 4, r, 22, 700, "white" if r <= 2 else GRAY, True)
    c.rule(388)
    c.text(20, 418, "Only odanacatib stayed in the top two.", 21, 700, OCHRE)
    c.text(20, 448, "The trial found more strokes on that drug.", 19, 500, INK)
    c.text(20, 474, "A consistent rank cannot resolve a safety risk.", 19, 400, GRAY)
    return c.finish()
