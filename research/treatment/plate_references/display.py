"""A compact test of separate readings against the hidden shared plate."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Separate readings got 77% right at 10 µM, 59% at lower levels and 57% within both blood estimates with adequate growth. A guess averages 50%."
CAPTION = "Each row gives every drug equal weight. The last row can include either level. Different groups of drugs qualified for each row."


def rows():
    with (HERE / "agreement.csv").open(encoding="utf8", newline="") as h:
        a = {
            r["scope"]: r
            for r in csv.DictReader(h)
            if r["outcome"] == "original" and r["method"] == "Raw"
        }
    out = [
        (int(a[k]["drugs"]), round(float(a[k]["correct"]) * 100))
        for k in ("10", "lower", "growth in blood")
    ]
    if out != list(zip([131, 92, 30], [77, 59, 57])):
        raise ValueError("Report mismatch")
    return out


def svg():
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="296" viewBox="0 0 428 296" role="img" aria-labelledby="t d">
<title id="t">How often did we get the order right?</title><desc id="d">{ALT}</desc>
<rect width="428" height="296" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="20" y="34" font-weight="700" font-size="20">How often did we get the order right?</text>"""
    ]
    for i, ((n, score), label) in enumerate(
        zip(rows(), ["High level", "Lower levels", "Blood and growth checks"])
    ):
        y = 70 + i * 68
        out.append(
            f'<text x="20" y="{y}" font-weight="600">{label} · {n} drugs</text><text text-anchor="end" x="408" y="{y}" font-weight="700">{score}%</text><rect x="20" y="{y + 11}" width="388" height="14" rx="4" fill="#d7e2df"/><rect x="20" y="{y + 11}" width="{3.88 * score:.2f}" height="14" rx="4" fill="#196b64"/><path d="M214 {y + 6}v24" stroke="#172c31" stroke-width="3"/>'
        )
    out.append(
        '<text x="20" y="270" font-size="15">0%</text><text text-anchor="middle" x="214" y="270" font-weight="600">50% by chance</text><text x="408" y="270" font-size="15" text-anchor="end">100%</text></g></svg>'
    )
    return "\n".join(out) + "\n"


def section(url):
    repo = url + "/blob/main/research/treatment/plate_references/"
    return f"""
  <details id="plate-references">
    <summary>Can we compare drugs tested separately?</summary>
    <p><strong>Separate tests gave us a clue at high drug levels.</strong> They got the order right 77% of the time. That dropped to 57% among 30 medicines that fit our blood estimates and growth checks.</p>
    <p>We hid a lab test where two medicines were measured together. We used a separate test for each at the same concentration to guess which moved gene activity further in the direction we wanted. Then we checked the hidden result.</p>
    <figure style="margin:1rem 0"><a href="plate-references.svg"><img src="plate-references.svg" alt="{ALT}" width="428" height="296" style="height:auto;width:100%;max-width:31rem"></a><figcaption>{CAPTION}</figcaption></figure>
    <p>We found 37 pairs we could try to compare this way, involving 17 medicines. At the levels that fit both checks we could test the shortcut on only eight shared plates. The result could be luck.</p>
    <p>At the high level both ParticleGAN runs got about 76% right. Using other drugs as reference points gave the same result. Only 15 medicines changed positions between the separate and shared tests. A repeated position can make tests look more alike.</p>
    <p>We can use the high-level pattern to plan a check in a new lab. Keep the missing lower tests. A change in leukemia cells cannot tell us whether a drug prevents fractures.</p>
    <p><a href="{repo}README.md">How we checked</a> · <a href="plate-references.csv">Compare the methods</a> · <a href="{repo}reach.csv">Count the possible pairs</a> · <a href="{repo}ranges.csv">Check uncertainty</a></p>
  </details>
"""
