"""Plot how often large score differences kept their order."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHART = [["Other lab", 59, 74], ["Hidden test", 77, 88], ["Separate repeats", 67, 90]]
ALT = "At the high level the clearest quarter improved agreement from 59 to 74% across labs, from 77 to 88% on hidden tests and from 67 to 90% on separate repeats."
CAPTION = "All three checks used the same type of leukemia cell. Each drug gets equal weight. Chance averages 50%."


def verify():
    with (HERE / "performance.csv.gz").open("rb") as raw:
        import gzip
        import io

        with gzip.GzipFile(fileobj=raw) as gz:
            data = csv.DictReader(io.TextIOWrapper(gz, encoding="utf-8"))
            rows = {
                (r["group"], r["percent"]): round(100 * float(r["accuracy"]))
                for r in data
                if r["scope"] == "High"
                and r["target"] != "corrected"
                and r["method"] == "Raw"
            }
    for label, before, after in CHART:
        code = {"Hidden test": "Listed", "Separate repeats": "Separate"}.get(
            label, "External"
        )
        if [before, after] != [rows[code, "100"], rows[code, "25"]]:
            raise ValueError("Chart mismatch")


def svg():
    verify()
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="302" viewBox="0 0 428 302" role="img" aria-labelledby="t d">
<title id="t">Which comparisons held up?</title><desc id="d">{ALT}</desc>
<rect width="428" height="302" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="20" y="34" font-size="21" font-weight="700">Which comparisons held up?</text>
<circle cx="28" cy="61" r="6" fill="#fff" stroke="#455d60" stroke-width="2"/><text x="43" y="67">All pairs</text>
<circle cx="191" cy="61" r="7" fill="#12675e"/><text x="206" y="67">Clearest quarter</text>"""
    ]
    for i, (title, left, right) in enumerate(CHART):
        y = 101 + i * 60
        start = 20 + (left - 35) * 6.45
        end = 20 + (right - 35) * 6.45
        out.append(
            f'<text x="20" y="{y}" font-weight="600">{title}</text><text x="335" y="{y}" text-anchor="end">{left}%</text><text x="351" y="{y}" text-anchor="middle">→</text><text x="408" y="{y}" text-anchor="end" font-weight="700" fill="#12675e">{right}%</text><path d="M20 {y + 20}H407" stroke="#d1dedc" stroke-width="5" stroke-linecap="round"/><path d="M116.75 {y + 9}v22" stroke="#44575d" stroke-width="2"/><path d="M{start} {y + 20}H{end}" stroke="#12675e" stroke-width="4"/><circle cx="{start}" cy="{y + 20}" r="6.5" fill="#fff" stroke="#455d60" stroke-width="2.5"/><circle cx="{end}" cy="{y + 20}" r="7" stroke="#f5f7f4" stroke-width="1.5" fill="#12675e"/>'
        )
    out.append(
        '<text x="20" y="280" font-size="15">35%</text><text text-anchor="middle" x="116.75" y="280" font-size="15" font-weight="600">50% chance</text><text x="408" y="280" font-size="15" text-anchor="end">95%</text></g></svg>'
    )
    return "\n".join(out) + "\n"


def section(url):
    repo = url + "/blob/main/research/treatment/close_calls/"
    return f"""
  <details id="close-calls">
    <summary>Can we trust the biggest differences between drugs?</summary>
    <p><strong>We can compare some drugs across labs.</strong> Keeping the quarter of pairs with the biggest differences raised agreement from 59% to 74%. None of those 1,188 pairs also met both our blood and growth checks.</p>
    <p>At a high lab concentration, we compared medicines tested separately. We kept the pairs furthest apart on a gene score. Did the drug with the higher score come out ahead again?</p>
    <figure style="margin:1rem 0"><a href="close-calls.svg"><img src="close-calls.svg" alt="{ALT}" width="428" height="302" style="height:auto;width:100%;max-width:31rem"></a><figcaption>{CAPTION}</figcaption></figure>
    <p>The two labs measured 103 medicines in the same type of leukemia cell at a high drug level. Only eight of the 1,188 pairs fit both blood estimates. None of those eight had adequate growth recorded for both medicines.</p>
    <p>In the second lab, ParticleGAN got 68% and 70% right on the pairs it chose. A simple comparison of the measured scores did better. On the same pairs chosen by that simpler rule, both ParticleGAN runs also reached 74%.</p>
    <p>We can use these large differences to plan lab comparisons at this level. They don’t show which medicine prevents fractures. We still need direct comparisons at lower levels with healthy cell growth.</p>
    <p><a href="{repo}README.md">Read the checks</a> · <a href="close-calls.csv">See all 1,188 pairs</a> · <a href="{repo}comparison.csv">Compare methods</a> · <a href="{repo}ranges.csv">Check uncertainty</a></p>
  </details>
"""
