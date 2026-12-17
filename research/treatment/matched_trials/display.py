"""A small comparison that also works on mobile and without scripts."""

import csv
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LABEL = "People with at least one fracture per 1,000"
TITLE = "Fractures in two Alzheimer’s trials"
ALT = "Fractures per 1,000 over 48 weeks. Placebo, lower dose and higher dose were 24, 28 and 37 in study 1, and 35, 27 and 39 in study 2."
ROWS = [
    [
        "Study 1 · 1,479 people",
        "Placebo",
        "24",
        "Lower dose",
        "28",
        "Higher dose",
        "37",
    ],
    [
        "Study 2 · 1,468 people",
        "Placebo",
        "35",
        "Lower dose",
        "27",
        "Higher dose",
        "39",
    ],
]
LIMIT = 42
HEIGHT = 381


def read(name):
    with (ROOT / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def values():
    groups = []
    for t in ("NCT00348309", "NCT00348140"):
        rows = [r for r in read("form.csv") if r["trial"] == t]
        assert f"{sum(int(r['people']) for r in rows):,}" in ROWS[len(groups)][0]
        groups.append(
            [str(round(1000 * int(r["any_fracture"]) / int(r["people"]))) for r in rows]
        )
    return groups


def svg():
    if [r[2::2] for r in ROWS] != values():
        raise ValueError("Stale comparison")
    pic = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 {HEIGHT}" width="428" height="{HEIGHT}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(TITLE)}</title><desc id="desc">{escape(ALT)}</desc>',
        f'<rect width="428" height="{HEIGHT}" fill="#f3f7f6" rx="12"/>',
        '<g font-family="system-ui,sans-serif" font-size="16" fill="#163836">',
        f'<text x="17" y="32" font-weight="700" font-size="19">{escape(TITLE)}</text>',
        f'<text x="17" y="58">{escape(LABEL)}</text>',
    ]
    y = 94
    for row in ROWS:
        pic.append(
            f'<text x="17" y="{y}" font-size="17" font-weight="700">{escape(row[0])}</text>'
        )
        for label, value in zip(row[1::2], row[2::2], strict=True):
            y += 32
            color = "#55677c" if label == "Placebo" else "#206c64"
            width = 224 * float(value) / LIMIT
            pic.extend(
                [
                    f'<text x="17" y="{y}">{label}</text>',
                    f'<rect x="126" y="{y - 14}" width="{width:.2f}" height="17" rx="2" fill="{color}"/>',
                    f'<text x="{135 + width:.2f}" y="{y}" font-weight="650">{value}</text>',
                ]
            )
        y += 43
    pic.extend(
        [
            f'<path d="M17 {HEIGHT - 46}H411" stroke="#c2d2ce"/>',
            f'<text x="17" y="{HEIGHT - 18}">Fewer people with fractures would be better.</text>',
            "</g></svg>",
        ]
    )
    return "\n".join(pic) + "\n"


def note(key):
    if key == "CHEMBL121":
        return '<span class="human-note"><a href="#matched-trials">What did the fracture forms show?</a></span>'
    return ""


def section(url):
    link = url + "/blob/main/research/treatment/matched_trials/"
    return f"""
  <details id="matched-trials">
    <summary>Did rosiglitazone prevent fractures?</summary>
    <p><strong>We found no clear fracture protection.</strong> We recovered counts from two Alzheimer’s trials. Their forms recorded 93 people with fractures among 2,947 who took part in the safety follow-up.</p>
    <figure style="margin:1rem 0"><a href="matched-trials.svg"><img src="matched-trials.svg" width="428" height="{HEIGHT}" alt="{escape(ALT)}" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Both studies followed people with Alzheimer’s for 48 weeks. The lower and higher doses were 2 and 8 mg. <a href="{link}form.csv">Source numbers</a></figcaption></figure>
    <p>At the higher dose there were more fractures in both studies. The counts are too small to say whether the drug made the difference. The trials enrolled people with Alzheimer’s. They did not test fracture prevention in people with osteoporosis.</p><p>ParticleGAN picked this drug in the Alzheimer’s search. No bone model picked it in its top ten. The safety results give us no reason to move it ahead.</p>
    <p><a href="{link}README.md">Compare the studies and see the limits</a> · <a href="matched-trials.csv">Combined estimates and intervals (CSV)</a> · <a href="https://difflabai.github.io/alz-perturb-gan/#matched-trials">Daily function</a></p>
  </details>
"""
