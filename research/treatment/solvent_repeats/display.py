"""Display the treatment funnel with the exact matched denominators."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "152 drugs with a matched comparison. 1 repeated at one or more levels, 1 at both selected levels and zero passed the growth check as well."
CASE = "CHEMBL1201746"


def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def counts():
    (main,) = [
        r
        for r in rows("coverage.csv")
        if r["panel"] == "Within blood estimate" and r["mode"] == "Main"
    ]
    select = rows("selected.csv")
    vals = [
        int(main["drugs"]),
        int(main["drugs_with_two"]),
        sum(r["repeated"] == "True" for r in select),
        sum(r["growth_clear"] == "True" for r in select),
    ]
    if (
        vals != [152, 1, 1, 0]
        or int(main["solvent_signal_sets"])
        or sum(r["matched"] == "True" for r in select) != 92
    ):
        raise ValueError("Check the matched comparison")
    return vals


def svg():
    vals = counts()
    labels = [
        "Drugs we could compare",
        "Repeated at any level",
        "Repeated at both levels",
        "Also passed the growth check",
    ]
    blocks = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="428" height="294" viewBox="0 0 428 294" role="img" aria-labelledby="t d">',
        '<title id="t">Did the signal repeat?</title><desc id="d">' + ALT + "</desc>",
        '<rect width="428" height="294" rx="14" fill="#f6f7f2"/>',
        '<g font-family="system-ui,sans-serif" font-size="17" fill="#193735">',
        '<text x="18" y="31" font-size="21" font-weight="700">Did the signal repeat?</text>',
        '<text x="18" y="58">Levels within our blood estimates</text>',
    ]
    for j, (val, label) in enumerate(zip(vals, labels, strict=True)):
        y = 80 + 47 * j
        bg = "#dcebe5" if val else "#e6e9e5"
        blocks.extend(
            [
                f'<rect x="14" y="{y - 7}" width="400" height="40" fill="{bg}" rx="7"/>',
                f'<text x="25" y="{y + 19}">{label}</text>',
                f'<text x="399" y="{y + 20}" font-size="21" font-weight="700" text-anchor="end">{val}</text>',
            ]
        )
    blocks.append(
        '<text x="18" y="278" font-size="15">Both levels could be checked for 92 drugs.</text></g></svg>'
    )
    return "\n".join(blocks) + "\n"


def note(key):
    if key != CASE:
        return ""
    return '<span class="human-note"><a href="#solvent-repeats">Three repeats came from adjacent positions on the same two plates. The upper level raised a growth warning.</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/solvent_repeats/"
    return f"""
  <details id="solvent-repeats">
    <summary>Did the change repeat without a drug?</summary>
    <p><strong>We found no repeats in the matching drug-free samples at these levels.</strong> We followed the same position across lab plates. We also checked positions on those plates where the cells got only the liquid used to carry the drug.</p>
    <figure style="margin:1rem 0"><a href="solvent-repeats.svg"><img src="solvent-repeats.svg" alt="{ALT}" width="428" height="294" style="height:auto;width:100%;max-width:31rem"></a><figcaption>A repeat needs two positives on different plates at the same level in the same cell group. A missing level leaves the comparison open.</figcaption></figure>
    <p>Pralatrexate repeated at three levels. No drug-free comparison did. All three came from neighboring wells on the same two plates. At the higher selected level, nearby cell growth was only 21% of normal.</p>
    <p>The two levels in between were tested on a different pair of plates. Both missed. This cannot tell us whether the drug would prevent fractures.</p>

    <p><a href="solvent-repeats.csv">Compare the 152 drugs</a> · <a href="{repo}README.md">How we checked</a> · <a href="{repo}single.csv">Every first positive</a></p>
  </details>
"""
