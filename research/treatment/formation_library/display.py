"""Display actual rank positions with a shared scale and the original test size."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = "Combined with ParticleGAN"
NAMES = {
    "08-F08": "L-165,041",
    "14-C08": "SKF 83959",
    "14-A08": "Spermidine",
    "11-C03": "H-8",
    "09-A10": "Leflunomide",
}
ALT = "Published compounds at ranks 120, 187, 441, 465 and 506 of 550. None in the first ten."


def table(n):
    with (HERE / n).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def results():
    rows = [r for r in table("results.csv") if r["pool"] == "near"]
    if len(rows) != 18 or any(
        (int(r["n"]), int(r["hits_total"]), int(r["hits10"])) != (550, 5, 0)
        for r in rows
    ):
        raise ValueError("Ranking changed")
    z = sorted(
        [
            (int(r["rank"]), r["code"])
            for r in table("retrieved.csv")
            if r["rule"] == MAIN
        ]
    )
    if z != list(zip([120, 187, 441, 465, 506], NAMES, strict=True)):
        raise ValueError("Changed rank")
    return z


def svg():
    blocks = []
    for i, (rank, code) in enumerate(results()):
        x = 156 + 200 * (rank - 1) / 549
        y = 118 + 35 * i
        blocks.append(
            f'<g transform="translate(0,{y})"><text x="22" y="5" font-weight="600">{NAMES[code]}</text><path d="M156,0 H356" stroke="#bccfce" stroke-width="3"/><circle cx="{x:.1f}" r="6.5" fill="#166253"/><text x="406" y="6" text-anchor="end" font-weight="700">{rank}</text></g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 428 317" width="428" height="317" role="img" aria-labelledby="t d">
<title id="t">Where did the five rank?</title><desc id="d">{ALT}</desc>
<rect width="428" height="317" rx="16" fill="#f4f8f7"/>
<g font-family="Arial,sans-serif" font-size="16" fill="#163438">
<text x="22" y="34" font-weight="700" font-size="22">Where did the five rank?</text>
<text x="22" y="60" fill="#40575e">Our ParticleGAN and CellGemma combination</text>
<text x="156" y="91" fill="#40575e">First</text><text x="356" y="91" text-anchor="end" fill="#40575e">Last</text>
{"".join(blocks)}
<text x="22" y="296" font-size="17" font-weight="700">First match at 120 of 550.</text></g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/formation_library/"
    return f"""
  <details id="formation-library">
    <summary>Did we recover the bone study’s candidates?</summary>
    <p><strong>No. None of the 18 rankings found one in ten picks.</strong> Of 1,280 samples, 550 compounds had a usable identity and comparable gene data. Five were on the original study’s list of 11.</p>
    <figure style="margin:1rem 0"><a href="formation-library.svg"><img src="formation-library.svg" width="428" height="317" alt="{ALT}" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Each dot marks one of the five. Ten random choices from 550 would miss all five about 91% of the time. We need more measured results to tell which rule is better.</figcaption></figure>
    <p><strong>What about leflunomide?</strong> It was the only one of the five with a verified medicine match. Very little of the drug tested remains in blood after oral use. The bone study measured an enzyme in mouse cells. We still lack evidence that it prevents fractures.</p>
    <p><a href="{repo}README.md">What we learned</a> · <a href="formation-library.csv">All rankings</a> · <a href="{repo}locations.csv">Where data were missing</a> · <a href="{repo}REPLAY.md">Check our work</a></p>
  </details>
"""
