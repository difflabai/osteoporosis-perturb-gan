"""Show the same warning comparison with fewer inputs and a simpler search."""

import argparse
from html import escape
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
PATH = HERE.parents[2] / "docs/warning-repeats.svg"
PG = "ParticleGAN"


def render():
    s = pd.read_csv(HERE / "text_controls/summary.csv")
    t = s[s.target == "all"].set_index(["arm", "rule"], verify_integrity=True)
    order = [
        ("reference", PG, "Original cell profile"),
        ("all", PG, "All four profiles"),
        ("without generated profile", PG, "No generated profile"),
        ("prefix", PG, "Drug text instead"),
        ("without CellGemma", PG, "No CellGemma"),
    ]
    v = t.loc[("all", PG)]
    if not (v.parents == 79 and v.flagged == 13 and v.runs == 12 and v.choices == 20):
        raise ValueError("Different experiment")
    ink = "#122f40"
    muted = "#435b67"
    signal = "#006b66"
    dark = "#1f506d"
    soft = "#c9d7d9"
    b = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 678 586" role="img" aria-labelledby="title desc">',
        '<title id="title">Which cell information helps flag low activity?</title>',
        '<desc id="desc">Fraction of pairs with the warning ranked first. The same 79 compounds were regrouped twelve times. Whiskers are 95% family intervals. Warnings found are averages of twenty choices per split.</desc>',
        '<rect width="678" height="586" rx="18" fill="#f6f9f8"/>',
        '<g font-family="Arial, sans-serif">',
    ]

    def text(x, y, msg, size=21, color=ink, weight=400, align="start"):
        b.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{color}">{escape(str(msg))}</text>'
        )

    def line(x, y, w, h, color=soft, k=2):
        b.append(
            f'<path d="M{x:.1f} {y} L{w:.1f} {h}" fill="none" stroke="{color}" stroke-width="{k}" stroke-linecap="round"/>'
        )

    def loc(v):
        return 268 + (v - 0.20) * 370

    text(21, 39, "Which drug raised a warning?", 30, ink, 700)
    text(21, 74, "We changed the inputs to the same ParticleGAN search.", 22, muted)
    text(21, 121, "Input", 20, muted, 600)
    text(393, 121, "Correct order", 20, muted, 600, "middle")
    text(655, 121, "Found", 20, muted, 600, "end")
    line(22, 136, 655, 136)
    for tick in [0.2, 0.5, 0.8]:
        x = loc(tick)
        line(x, 143, x, 423, "#758996" if tick == 0.5 else soft)
        text(x, 452, f"{tick:.0%}", 20, muted, 500, "middle")
    for j, (k, rule, title) in enumerate(order):
        r = t.loc[(k, rule)]
        y = 167 + 56 * j
        color = signal if j < 2 else dark
        text(21, y + 8, title, 21, ink, 700 if j < 2 else 400)
        line(loc(r.low), y, loc(r.high), y, color, 5)
        b.append(
            f'<circle cx="{loc(r["mean"]):.1f}" cy="{y}" r="9" fill="{color}" stroke="#fff" stroke-width="2"/>'
        )
        text(566, y + 8, f"{r['mean']:.0%}", 23, color, 700, "end")
        text(655, y + 8, f"{r.mean_found:.1f}", 23, ink, 500, "end")
    line(22, 470, 655, 470)
    text(21, 505, "Found = warnings caught in 20 checks, averaged over", 21, ink, 500)
    text(21, 534, "12 ways of grouping the same 79 compounds.", 21, ink, 500)
    text(21, 566, "Lines show 95% intervals. Chance ordering is 50%.", 21, muted)
    return "\n".join([*b, "</g>", "</svg>", ""])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    if p.parse_args().check:
        if PATH.read_text() != render():
            raise ValueError(PATH)
    else:
        PATH.write_text(render())
