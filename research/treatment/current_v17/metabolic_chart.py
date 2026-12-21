"""Build the patient comparison from the archived counts, without a plotting dependency."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, OCHRE, TEAL, Canvas

HERE = Path(__file__).parent


def table(path):
    with (HERE / path).open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def one(rows, **keys):
    found = [r for r in rows if all(r[k] == v for k, v in keys.items())]
    if len(found) != 1:
        raise ValueError("Check the trial panel")
    return found[0]


def render():
    base = table("fall_risk/estimates.csv")
    rows = [
        one(base, population=k, term=t, severity="serious")
        for t in ["Hypoglycaemia", "Fall"]
        for k in ["CAROLINA", "all other masked"]
    ]

    def rate(r):
        a, n, b, m = (int(r[k]) for k in "anbm")
        return 1000 * a / n, 1000 * b / m

    if not [a < b for a, b in map(rate, rows)] == [True, True, True, False]:
        raise ValueError("Revisit interpretation")
    title = "Falls went the other way this time."
    alt = (
        "Serious reports per 1,000, DPP-4 inhibitor versus sulfonylurea. "
        + " ".join(
            f"{r['term']} {r['population']} {rate(r)[0]:.1f} versus {rate(r)[1]:.1f}."
            for r in rows
        )
        + " Just ten people with serious fall reports in the other trials."
    )
    c = Canvas(588, title, alt)
    c.text(20, 34, "Osteoporosis   /   Diabetes medicines", 19, 700, TEAL)
    c.text(20, 76, title, 26, 700)
    c.text(20, 107, "People with a serious report per 1,000", 20, 400, GRAY)
    for j, (name, col) in enumerate(
        [("DPP-4 inhibitor", TEAL), ("Sulfonylurea", OCHRE)]
    ):
        x = 20 + j * 245
        c.parts.append(f'<rect x="{x}" y="129" width="18" height="14" fill="{col}"/>')
        c.text(x + 28, 142, name, 19, 700, col)
    for i, r in enumerate(rows):
        y = 205 + i * 65 + int(i > 1) * 38
        if not i % 2:
            c.text(
                20,
                y - 20,
                "Serious low blood sugar" if not i else "Serious falls",
                21,
                700,
            )
        c.text(20, y + 17, "CAROLINA" if not i % 2 else "Other trials", 18, 700)
        c.text(
            20,
            y + 39,
            r["complete"] + (" trial" if not i % 2 else " trials"),
            17,
            400,
            GRAY,
        )
        for j, (pct, col) in enumerate(zip(rate(r), (TEAL, OCHRE), strict=True)):
            width = 20 * pct
            if not 1 < width < 306:
                raise ValueError("Revisit bar scale")
            pos = y + j * 23
            c.parts.append(
                f'<rect x="148" y="{pos}" width="{width:.1f}" height="14" rx="2" fill="{col}"/>'
            )
            c.text(158 + width, pos + 14, f"{pct:.1f}", 18, 700, col)
    c.rule(494)
    c.text(20, 522, "Only 10 people had a serious fall report", 21, 700)
    c.text(20, 547, "in the four other trials. Too few to tell.", 21, 700)
    c.text(20, 574, "Crude rates. Follow-up varied across studies.", 17, 400, GRAY)
    return c.finish()
