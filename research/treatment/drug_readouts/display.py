"""Show the number of confirmed results within each five-slot list."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = [
    ["Tissue + CellGemma + ParticleGAN", "Combined with ParticleGAN", 0],
    ["Tissue + CellGemma", "Combined with measured cells", 0],
    ["Three neighbors", "Chemical similarity", 0],
    ["Denosumab", "Bone score alone", 0],
]
ALT = "None of the four methods found either of two warning signals in its first five picks."
TITLE = "Warnings found in five picks"


def verify():
    with (HERE / "results.csv").open(encoding="utf8", newline="") as f:
        r = {v["rule"]: v for v in csv.DictReader(f) if v["panel"] == "all"}
    for name, _, hits in ROWS:
        row = r[name]
        if (
            int(row["hits"]) != hits
            or int(row["n"]) != 48
            or int(row["unknown"]) != 0
            or int(row["positive"]) != 2
        ):
            raise ValueError("Changed comparison")
    if len(r) != 22:
        raise ValueError("Missing rules")


def svg():
    verify()
    rows = []
    for i, (_, label, n) in enumerate(ROWS):
        y = 96 + 57 * i
        bars = "".join(
            f'<rect x="{u * 76}" y="10" width="70" height="11" rx="3" fill="{("#126556" if u < n else "#dbe7e5")}"/>'
            for u in range(5)
        )
        rows.append(
            f'<g transform="translate(24,{y})"><text font-size="17" font-weight="600">{label}</text><text x="374" text-anchor="end" font-size="19" font-weight="700">{n} / 5</text>{bars}</g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 314" width="428" height="314" role="img" aria-labelledby="title desc">
<title id="title">{TITLE}</title>
<desc id="desc">{ALT}</desc>
<rect width="428" height="314" fill="#f4f8f7" rx="15"/>
<g font-family="Arial, sans-serif" fill="#163438">
<text x="23" y="35" font-weight="700" font-size="22">{TITLE}</text>
<text x="23" y="61" fill="#40575e" font-size="16">2 warnings among 48 compounds</text>
{"".join(rows)}
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/drug_readouts/"
    return f"""
  <details id="drug-readouts">
    <summary>Could any ranking spot a warning for bone formation?</summary>
    <p><strong>All 22 rankings missed both warnings in their first five picks.</strong> A drug could look good on bone breakdown while also slowing formation.</p>
    <p>We found two clear drops in a marker of bone formation among 48 compounds. With ParticleGAN and CellGemma, scriptaid ranked 35th and AGK2 ranked 38th.</p>
    <figure style="margin:1rem 0"><a href="drug-readouts.svg"><img src="drug-readouts.svg" alt="{ALT}" width="428" height="314" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Here a higher count would mean we spotted more warnings. Two compounds lacked a clear measurement.</figcaption></figure>
    <p>One of the five picks, bromosporine, raised a separate concern about cell activity. Measure both formation and cell health before advancing a compound.</p>
    <p>Each list draws from the same 48 compounds. We used earlier results to check the rankings. This comparison needs a fresh test.</p>
    <p><a href="{repo}README.md">See the picks and limits</a> · <a href="drug-readouts.csv">Download all 22 comparisons</a> · <a href="{repo}REPLAY.md">Check our work</a></p>
  </details>
"""
