"""The three-pattern comparison, available even without JavaScript."""

import csv
from functools import cache
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TITLE = "What survived the comparison?"
ALT = "158 medicines tested. 14 repeat gene changes, 9 closer to the intended pattern. 7 growth warnings, 2 clear and 0 missing growth checks. Eight were above our blood estimate. We lacked one estimate."
HEADING = "Bone · 158 medicines at one high level"
SUMMARY = "Nine of 158 drugs matched the bone pattern on both readings. Three kept the match at a lower level. All three raised growth warnings there."
MODEL = "Each new ParticleGAN list found two matches. A model using PC3 cell responses found four, three with growth warnings. ParticleGAN and the simple average both found alpelisib and azacitidine."
NOTE = "matched the bone pattern at a high level"
FOOT = ["3 of 8 matched at both levels.", "One more lacked the lower test."]
BLOOD = "Eight were above our blood estimate. We lacked one estimate."
HEIGHT = 381


@cache
def rows(name):
    with (ROOT / name).open(encoding="utf8", newline="") as f:
        return {row["key"]: row for row in csv.DictReader(f)}


def counts():
    table = rows("drugs.csv").values()
    repeated = [r for r in table if r["repeat"] == "True"]
    closer = [r for r in repeated if r["hit"] == "True"]
    colors = [
        sum(r["growth"] == g for r in closer) for g in ("warning", "clear", "unknown")
    ]
    found = [
        len(table),
        len(repeated),
        len(closer),
        *colors,
        sum(r["blood"] == "above" for r in closer),
        sum(r["lower_hit"] == "True" for r in closer),
        sum(bool(r["lower_hit"]) for r in closer),
    ]
    if found != [158, 14, 9, 7, 2, 0, 8, 3, 8] or {r["key"] for r in closer} != set(
        rows("matches.csv")
    ):
        raise ValueError("Stale three-pattern summary")
    return found


def svg():
    _, repeated, hits, warn, clear, unknown, *_ = counts()
    pic = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 {HEIGHT}" width="428" height="{HEIGHT}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{TITLE}</title><desc id="desc">{escape(ALT)}</desc>',
        f'<rect width="428" height="{HEIGHT}" fill="#f3f7f6" rx="14"/>',
        '<g font-family="system-ui,sans-serif" font-size="17" fill="#163836">',
        f'<text x="18" y="32" font-weight="700" font-size="20">{TITLE}</text>',
        f'<text x="18" y="60">{HEADING}</text>',
    ]
    for i, (label, total) in enumerate(
        [("Gene change repeated", repeated), ("Best match for this pattern", hits)]
    ):
        y = 101 + i * 57
        pic.append(
            f'<text x="18" y="{y}" font-weight="600">{label}</text><text x="407" y="{y}" text-anchor="end" font-weight="700">{total}</text>'
        )
        for j in range(repeated):
            fill = "#246864" if j < total else "#d2dfdf"
            pic.append(
                f'<rect x="{18 + j * 28}" y="{y + 9}" width="23" height="14" rx="3" fill="{fill}"/>'
            )
    pic.append(
        f'<text x="18" y="219" font-weight="650">Growth test for the {hits} closest matches</text>'
    )
    for i, (label, n, color) in enumerate(
        [
            ("Low growth", warn, "#983912"),
            ("Clear", clear, "#275856"),
            ("Missing", unknown, "#475970"),
        ]
    ):
        x = 18 + i * 139
        pic.append(
            f'<text x="{x}" y="249" fill="{color}">{label}</text><text x="{x}" y="279" font-weight="700" font-size="23" fill="{color}">{n}</text>'
        )
    pic.extend(
        [
            '<path d="M18 297H410" stroke="#b8cdca"/>',
            f'<text x="18" y="329" font-weight="700">{FOOT[0]}</text>',
            f'<text x="18" y="356">{FOOT[1]}</text>',
            "</g></svg>",
        ]
    )
    return "\n".join(pic) + "\n"


def note(key):
    row = rows("matches.csv").get(key)
    if not row:
        return ""
    flag = {
        "clear": "Growth check clear",
        "warning": "Growth warning",
        "unknown": "Growth unknown",
    }[row["growth"]]
    blood = (
        "above the blood estimate"
        if row["blood"] == "above"
        else "blood estimate missing"
    )
    return f'<span class="human-note"><a href="#three-patterns">Gene change {NOTE}</a>. {flag}, {blood}.</span>'


def section(url):
    link = url + "/blob/main/research/treatment/specificity/"
    return f"""
  <details id="three-patterns">
    <summary>Did the same drugs match other patterns too?</summary>
    <p><strong>The three drugs that matched twice at both levels slowed growth.</strong> {SUMMARY}</p>
    <figure style="margin:1rem 0"><a href="three-patterns.svg"><img src="three-patterns.svg" width="428" height="{HEIGHT}" alt="{escape(ALT)}" style="height:auto;width:100%;max-width:31rem"></a><figcaption>One block per medicine with a repeat change. We also asked which of three patterns it best opposed on both readings. {BLOOD}</figcaption></figure>
    <p>We compared the same sample with patterns from lung, bone and brain studies. We used the 872 genes they share and set a threshold for each. That changes the test. Of the 11 earlier signals, 9 passed both rules. A match cannot show that a drug helps people.</p>
    <p><strong>Ten picks per method.</strong> {MODEL} Replacing generated inputs with measured ones left both new ParticleGAN lists unchanged.</p>
    <p><a href="{link}README.md">Which medicines matched and why we stopped</a> · <a href="three-patterns.csv">All 158 medicines (CSV)</a> · <a href="{link}methods.csv">All 51 lists (CSV)</a></p>
  </details>"""
