"""Show what a five-pick comparison can establish."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "The four-gene score found two warnings in five. Dropping CTSK left none. In a different study the full score found one, with 25 warnings among 52 compounds."
TITLE = "Warnings among five picks"
ROWS = [
    ["Four inferred genes", 2],
    ["Without CTSK", 0],
    ["Same four genes, other study", 1],
]
NOTE = "Two studies used different cells and timing."


def table(name):
    with (HERE / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def verify():
    w = {r["check"]: r for r in table("warning_tests.csv")}
    for key, (_, n), size in zip(
        ["original", "without CTSK", "other study"], ROWS, [37, 37, 52], strict=True
    ):
        if int(w[key]["hits"]) != n or int(w[key]["n"]) != size:
            raise ValueError("Changed warnings")
    if int(w["other study"]["warnings"]) != 25:
        raise ValueError("Changed base rate")


def svg():
    verify()
    blocks = []
    for i, (label, n) in enumerate(ROWS):
        y = 103 + 68 * i
        bars = "".join(
            f'<rect x="{u * 76}" y="12" width="70" height="13" rx="3" fill="{("#95441e" if u < n else "#dce7e6")}"/>'
            for u in range(5)
        )
        blocks.append(
            f'<g transform="translate(24,{y})"><text font-size="17" font-weight="600">{label}</text><text x="374" text-anchor="end" font-size="20" font-weight="700">{n} / 5</text>{bars}</g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 294" width="428" height="294" role="img" aria-labelledby="title desc">
<title id="title">{TITLE}</title>
<desc id="desc">{ALT}</desc>
<rect width="428" height="294" fill="#f4f8f7" rx="15"/>
<g font-family="Arial, sans-serif" fill="#163438">
<text x="23" y="35" font-weight="700" font-size="22">{TITLE}</text>
<text x="23" y="62" fill="#40575e" font-size="16">{NOTE}</text>
{"".join(blocks)}
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/wider_tests/"
    return f"""
  <details id="wider-tests">
    <summary>Can we spot drugs that slow bone formation?</summary>
    <p><strong>We can’t rely on the score to spot a problem with bone formation.</strong> The combined ParticleGAN and CellGemma ranking missed both warnings. One other score found both, but it depended on a single gene.</p>
    <p>AGK2 ranked first and scriptaid fifth among 37 compounds. Removing CTSK pushed them to 11th and 16th. All four genes in this score were inferred from other genes.</p>
    <figure style="margin:1rem 0"><a href="wider-tests.svg"><img src="wider-tests.svg" alt="{ALT}" width="428" height="294" style="height:auto;width:100%;max-width:31rem"></a><figcaption>The first study had two confirmed warnings in 37 compounds. In the second, almost half the compounds had warnings.</figcaption></figure>
    <p>With 25 warnings among 52 compounds, five random picks would average 2.4 warnings. Our score found one. The studies used different cells and read the marker on different days.</p>
    <p><a href="{repo}README.md">What we checked</a> · <a href="{repo}outcomes.csv">Each compound</a> · <a href="wider-tests.csv">Download the comparison</a> · <a href="{repo}REPLAY.md">Reproduce the results</a></p>
  </details>
"""
