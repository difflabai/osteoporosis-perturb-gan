"""Compare equal-sized lists without treating predictions as missing outcomes."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Matches in ten picks without and with the extra lab. Original test 3 and 6. Repeat check 2 and 4. Other drug families 1 and 2."
CASE = "CHEMBL107"
NAMES = ["Without THP-1", "With THP-1"]
EXPECTED = [3, 6, 2, 4, 1, 2]


def rows(file):
    with (HERE / file).open(newline="", encoding="utf-8") as data:
        return list(csv.DictReader(data))


def counts():
    table = {(r["pool"], r["method"]): int(r["hits"]) for r in rows("methods.csv")}
    other = {
        r["method"]: int(r["hits"])
        for r in rows("history_methods.csv")
        if r["pool"] == "all"
    }
    numbers = [table[k, m] for k in ("Original", "10 µM") for m in NAMES] + [
        other[m] for m in NAMES
    ]
    if numbers != EXPECTED:
        raise ValueError("Predictions changed")
    return numbers


def svg():
    values = counts()
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="428" height="372" viewBox="0 0 428 372" role="img" aria-labelledby="t d">',
        '<title id="t">Did another lab improve our picks?</title><desc id="d">'
        + ALT
        + "</desc>",
        '<rect width="428" height="372" rx="14" fill="#f6f7f2"/>',
        '<g font-family="system-ui,sans-serif" font-size="16" fill="#193735">',
        '<text x="18" y="30" font-size="21" font-weight="700">Gene matches in ten picks</text>',
        '<text x="18" y="54">Each dot represents one choice.</text>',
    ]
    for k, title in enumerate(
        [
            "Original test · 186 drugs",
            "Repeat check · 158 drugs",
            "Other families · 88 drugs",
        ]
    ):
        y = 85 + k * 99
        parts.append(
            f'<text x="18" y="{y}" font-size="17" font-weight="700">{title}</text>'
        )
        for index, name in enumerate(["Without lab", "With lab"]):
            count = values[k * 2 + index]
            ink = ["#405a63", "#11685f"][index]
            yy = y + 25 + index * 24
            parts.append(f'<text x="18" y="{yy}">{name}</text>')
            for step in range(10):
                color = ink if step < count else "#f6f7f2"
                stroke = ink if step < count else "#879793"
                parts.append(
                    f'<circle cx="{140 + 21 * step}" cy="{yy - 6}" r="7" fill="{color}" stroke="{stroke}" stroke-width="1.5"/>'
                )
            parts.append(
                f'<text x="405" y="{yy}" text-anchor="end" font-size="18" font-weight="700" fill="{ink}">{count} / 10</text>'
            )
        if k < 2:
            parts.append(f'<path d="M18 {y + 65}h392" stroke="#d0dbd6" fill="none"/>')
    parts.append(
        '<text x="18" y="358" font-size="15">Filled dots show gene changes in cells.</text></g></svg>'
    )
    return "\n".join(parts) + "\n"


def note(key):
    if key != CASE:
        return ""
    return '<span class="human-note"><a href="#borrow-cells">The extra lab moved colchicine into the top ten. Growth fell.</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/borrow_cells/"
    return f"""
  <details id="borrow-cells">
    <summary>Can a second lab help find bone-related gene changes?</summary>
    <p><strong>It helped us find six signals instead of three.</strong> We gave the same model one extra clue, each drug’s effect in the same type of leukemia cell at a different lab. Four of its ten picks passed the repeat check, up from two. None of those four fit the blood estimates.</p>
    <figure style="margin:1rem 0"><a href="borrow-cells.svg"><img src="borrow-cells.svg" alt="{ALT}" width="428" height="372" style="height:auto;width:100%;max-width:31rem"></a><figcaption>We hid known results and picked ten drugs with and without the extra lab data. Each pair of rows covers the same drugs. The repeat check uses the original samples. The last test uses a separate group of drugs.</figcaption></figure>
    <p>Colchicine moved from 78th to sixth. The gene change held up at two levels, but growth fell at both. The only extra hit in a second set of drugs was dasatinib. It missed the lower test and had a growth warning. <a href="{repo}README.md">Check the measurements</a></p>
    <p><strong>What’s still missing?</strong> Dabrafenib still needs two gene tests at much lower levels. The new lab had too few genes to score it. The amount used there was 4,096 times the higher level we need. These cells stand in for a process that breaks down bone. A drug would still have to slow bone loss without harming bone formation and ultimately prevent fractures.</p>
    <p><a href="{repo}MODELS.md">How ParticleGAN did</a> · <a href="borrow-cells.csv">Compare all 186 original drugs (CSV)</a> · <a href="{repo}history_drugs.csv">Other 88 drugs</a></p>
  </details>"""
