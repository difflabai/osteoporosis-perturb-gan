"""Show how two real lab warnings moved through the matched bone ranking."""

import csv
from pathlib import Path

from .comparators_chart import GRAY, INK, TEAL, Canvas

HERE = Path(__file__).resolve().parent
P = HERE / "formation_bridge"
COLS = ["AGK2", "Scriptaid"]
METHODS = [
    ("Breakdown · reversal · ParticleGAN", "Match against bone breakdown"),
    ("Formation · reversal · ParticleGAN", "Match against bone formation"),
    ("Formation · reversal · measured", "Use measured formation"),
    ("Reversal + Formation · CellGemma · ParticleGAN", "Formation match + CellGemma"),
    ("Tissue + Formation · CellGemma · ParticleGAN", "Main test with CellGemma"),
    ("breakdown_all", "Four selected genes"),
    ("Chemistry", "Chemical structure alone"),
]


def rows():
    with (P / "warnings.csv").open(encoding="utf-8") as f:
        a = [
            v
            for v in csv.DictReader(f)
            if v["pool"] == "near" and v["rule"] in dict(METHODS)
        ]
    with (P / "results.csv").open(encoding="utf-8") as f:
        totals = {
            v["rule"]: v
            for v in csv.DictReader(f)
            if v["pool"] == "near" and float(v["fraction"]) == 1
        }
    spots = {
        (v["rule"], v["name"]): int(v["rank"]) for v in a if v["outcome"] == "pass"
    }
    if len(spots) != len(a) or len(spots) != 2 * len(METHODS):
        raise ValueError("Missing warning")
    r = []
    for method, label in METHODS:
        p = [spots[method, name] for name in COLS]
        t = totals[method]
        if (
            int(t["n"]) != 37
            or int(t["hits_total"]) != 2
            or int(t["hits"]) != sum(j <= 5 for j in p)
            or len(set(p)) != 2
        ):
            raise ValueError("Inconsistent warning counts")
        r.append((label, *p))
    return r


def render():
    data = rows()
    title = "Did we catch either warning?"
    desc = (
        "Rank out of 37 for two compounds with a low bone formation reading. The first five are selected. "
        + " ".join(f"{k}. AGK2 {a}, Scriptaid {b}." for k, a, b in data)
    )
    c = Canvas(597, title, desc)
    c.text(20, 36, title, 25, 700)
    c.text(
        20, 67, "Ranks among 37 drugs. Filled ranks made the first five.", 18, 400, GRAY
    )
    c.text(20, 111, "How we ranked the drugs", 18, 700)
    for j, name in enumerate(COLS):
        c.text(385 + j * 100, 111, name, 18, 700, INK, True)
    c.rule(129)
    for i, (label, a, b) in enumerate(data):
        y = 158 + i * 49
        c.text(19, y + 6, label, 18, 700 if i in (1, 4) else 400)
        for j, pos in enumerate((a, b)):
            x = 385 + j * 100
            if pos <= 5:
                c.parts.append(
                    f'<rect x="{x - 24}" y="{y - 17}" width="48" height="34" rx="7" fill="{TEAL}"/>'
                )
            c.text(
                x,
                y + 6,
                pos,
                19,
                700 if pos <= 5 else 400,
                "#fff" if pos <= 5 else INK,
                True,
            )
        if i == 4:
            c.rule(y + 24)
    c.rule(479)
    c.text(20, 506, "The main test kept our earlier tissue score.", 18, 500)
    c.text(20, 530, "Only CellGemma’s input changed. We also tried", 18, 400, GRAY)
    c.text(20, 554, "matching drug RNA to bone formation directly.", 18, 400, GRAY)
    c.text(20, 578, "Removing one gene lost both four-gene hits.", 18, 400, GRAY)
    return c.finish()
