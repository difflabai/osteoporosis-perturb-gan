"""Compare full passes on both fixed rosters with the same denominator per column."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

P = Path(__file__).parent / "control_filter"
LABELS = {
    "Weakest of three": "Lowest of 3 predictions",
    "Previous ParticleGAN": "Earlier ParticleGAN",
    "ParticleGAN": "Control tests only",
    "Starting winner": "Before optimization",
    "Shuffled controls": "Shuffled control labels",
    "Equal vote": "Equal weights",
}


def rows():
    with (P / "summary.csv").open(encoding="utf8", newline="") as f:
        q = {
            (r["panel"], r["method"], r["selection"]): r
            for r in csv.DictReader(f)
            if r["job"] == "all"
        }

    def counts(name, where, sel="any"):
        r = q[where, name, sel]
        if int(r["picks"]) != (20 if where == "screen" else 5) or int(r["unresolved"]):
            raise ValueError("Unexpected number of results")
        return int(r["complete"])

    return [
        (
            label,
            counts(name, "screen"),
            counts(name, "screen", "first"),
            counts(name, "reserved"),
        )
        for name, label in LABELS.items()
    ]


def render():
    data = rows()
    title = "How many passed all three tests?"
    alt = (
        "Complete lab passes. First two columns use 20 slots. Requiring the first screen leaves 959 candidates. The last column uses five places for 12 familiar compounds. "
        + " ".join(f"{n}. {a}, {b}, {d}." for n, a, b, d in data)
    )
    c = Canvas(522, title, alt)
    c.text(20, 34, "Osteoporosis   /   Lab follow-up", 20, 700, TEAL)
    c.text(20, 76, title, 26, 700)
    head = [
        (308, "All", "1,476", "of 20"),
        (394, "First", "screen", "of 20"),
        (477, "Familiar", "12", "of 5"),
    ]
    for x, t, m, l in head:
        c.text(x, 116, t, 18, 700, INK, True)
        c.text(x, 137, m, 18, 700, INK, True)
        c.text(x, 161, l, 17, 400, GRAY, True)
    c.text(20, 154, "How we chose", 19, 700)
    c.rule(176)
    for j, (n, *v) in enumerate(data):
        y = 202 + j * 40
        if j == 2:
            c.parts.append(
                f'<rect x="11" y="{y - 19}" width="518" height="38" rx="7" fill="#e4efef"/>'
            )
        c.text(20, y + 6, n, 19, 700 if j == 2 else 500)
        for col, (x, a, b, d) in enumerate(head):
            c.text(
                x,
                y + 7,
                v[col],
                23,
                700,
                TEAL if v[col] == max(r[col + 1] for r in data) else INK,
                True,
            )
    c.rule(431)
    c.text(20, 459, "Only cortisone acetate passed among the 12.", 19, 700, OCHRE)
    c.text(20, 486, "It carries a fracture warning. The three columns", 19, 400, GRAY)
    c.text(20, 508, "overlap. No test here measured fractures.", 19, 400, GRAY)
    return c.finish()
