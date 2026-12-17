"""How many repeat signals would a ten-place shortlist retain?"""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = "CHEMBL1201746"
ALT = "Ranking by the first reading kept 99.8% of signals that repeated. The full pattern kept 76.3%. ParticleGAN kept 89.9% and 96.6%."


def counts():
    with (HERE / "orders.csv").open(encoding="utf-8", newline="") as f:
        rows = {r["method"]: r for r in csv.DictReader(f) if r["plan"] == "ten"}
    vals = []
    for method in [
        "First",
        "Profile",
        "ParticleGAN 1200 / 22",
        "ParticleGAN 1200 / 251",
    ]:
        row = rows[method]
        if int(row["replays"]) != 5000 or int(row["drugs"]) != 126:
            raise ValueError("Verify retest budget")
        vals.append(round(float(row["kept_fraction"]) * 100, 1))
    if vals != [99.8, 76.3, 89.9, 96.6]:
        raise ValueError("Check copy and labels")
    return vals


def svg():
    vals = counts()
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="428" height="334" viewBox="0 0 428 334" role="img" aria-labelledby="t d">',
        '<title id="t">Which repeats did a list of ten catch?</title><desc id="d">'
        + ALT
        + "</desc>",
        '<rect width="428" height="334" rx="14" fill="#f6f7f2"/>',
        '<g font-family="system-ui,sans-serif" font-size="17" fill="#193735">',
        '<text x="18" y="31" font-size="20" font-weight="700">How many repeats did we catch?</text>',
        '<text x="18" y="58">Ten picks from 126 drugs each time</text>',
    ]
    for i, name in enumerate(
        [
            "First reading alone",
            "All 978 genes",
            "ParticleGAN · run 1",
            "ParticleGAN · run 2",
        ]
    ):
        y = 91 + 56 * i
        bg = ["#11695f", "#3e6179", "#735983", "#735983"][i]
        pieces.extend(
            [
                f'<text x="18" y="{y}">{name}</text>',
                f'<text x="409" y="{y}" font-weight="700" text-anchor="end">{vals[i]:.1f}%</text>',
                f'<rect x="18" y="{y + 10}" width="391" height="14" fill="#dee5e0" rx="4"/>',
                f'<rect x="18" y="{y + 10}" width="{391 * vals[i] / 100:.2f}" height="14" rx="4" fill="{bg}"/>',
            ]
        )
    pieces.append(
        '<text x="18" y="315" font-size="16">5,000 ways to order the same lab readings</text></g></svg>'
    )
    return "\n".join(pieces) + "\n"


def note(key):
    if key != CASE:
        return ""
    return '<span class="human-note"><a href="#repeat-pattern">Both signals repeated. Growth nearby was only 21% of normal.</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/repeat_pattern/"
    return f"""
  <details id="repeat-pattern">
    <summary>Can we predict which results will repeat?</summary>
    <p><strong>Keep checking the first positives.</strong> The full pattern missed one of five repeats among ten picks in our first comparison. The apparent improvement in average error was uncertain and disappeared at lower levels within the blood estimate.</p>
    <p>We hid a second reading for each of 126 drugs in leukemia cells. We asked which ten to check again. A repeat means the gene test was positive twice at the same drug level.</p>
    <figure style="margin:1rem 0"><a href="repeat-pattern.svg"><img src="repeat-pattern.svg" alt="{ALT}" width="428" height="334" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Of all the signals that repeated, what share made the list? We changed the order of the lab plates and counted again. The drugs were all tested at 10 µM, often above levels in blood.</figcaption></figure>
    <p><strong>At levels that fit our blood estimates</strong> we checked the available plates separately. Pralatrexate repeated at both selected levels within the blood estimate. At the higher level, the nearby growth reading was only 21% of normal. These results cannot show whether a drug prevents fractures.</p>
    <p><a href="repeat-pattern.csv">All ways of choosing repeats</a> · <a href="{repo}README.md">See the comparison</a> · <a href="{repo}within_by_label.csv">Readings by cell label</a></p>
  </details>
"""
