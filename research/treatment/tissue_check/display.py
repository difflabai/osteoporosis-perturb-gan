"""Show the tissue control in terms of the group actually tested."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "In 15 women per group, markers of bone breakdown were lower with denosumab in 205 of 225 comparisons. Formation markers were lower in 197 of 225. The same women appear in many comparisons."


def rows(filename):
    with (HERE / filename).open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def svg():
    parts = []
    (r,) = [v for v in rows("design.csv") if v["primary"] == "True"]
    scores = [int(r[k + "_pairs_lower"]) for k in ["breakdown", "formation"]]
    if scores != [205, 197] or int(r["breakdown_pairs"]) != 225:
        raise ValueError("Different counts")
    for i, label in enumerate(["Bone breakdown", "Bone formation"]):
        y = 135 + 81 * i
        n = scores[i]
        w = 382 * n / 225
        parts.append(f"""<g transform="translate(22,{y})">
        <text font-size="18" font-weight="600">{label}</text><text x="383" font-size="18" text-anchor="end" font-weight="700">{n} of 225</text>
        <rect y="15" width="382" height="19" rx="4" fill="#dbe7e4"/>
        <rect y="15" width="{w:.2f}" height="19" rx="4" fill="#196f69"/>
        <path stroke="white" stroke-width="2" d="M191 15 v19"/>
        </g>""")
    parts.append(
        '<text x="22" y="96" font-size="16">Lower than placebo in these comparisons</text><text x="22" y="289" font-size="15" fill="#40575e">Each woman appears in 15 comparisons.</text>'
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="318" viewBox="0 0 428 318" role="img" aria-labelledby="title desc">
<title id="title">What changed with denosumab?</title>
<desc id="desc">{ALT}</desc>
<rect width="428" height="318" rx="16" fill="#f5f9f7"/>
<g font-family="Arial, sans-serif" fill="#163438">
<text x="22" y="36" font-size="21" font-weight="700">What changed with denosumab?</text>
<text x="22" y="63" font-size="16" fill="#40575e">15 women in each group</text>
{"".join(parts)}
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/tissue_check/"
    return f"""
  <details id="tissue-check">
    <summary>Can our test recognize a known bone response?</summary>
    <p><strong>Our broad gene score missed a known change in bone.</strong> A focused check picked it up in the same 30 samples. We need to measure both bone breakdown and bone formation.</p>
    <p>We checked biopsies from 15 women given denosumab and 15 given placebo. Markers of bone breakdown were usually lower with denosumab. Formation markers were also lower.</p>
    <figure style="margin:1rem 0"><a href="tissue-check.svg"><img src="tissue-check.svg" alt="{ALT}" width="428" height="318" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Each comparison pairs one woman from each group. The same 30 women appear in all 225 comparisons. A result near 50% means the groups were hard to distinguish.</figcaption></figure>
    <p>The breakdown markers were chosen with knowledge of this study. These results help us choose what to measure. They tell us little about a new drug’s ability to prevent fractures.</p>
    <p><a href="{repo}README.md">How we checked</a> · <a href="tissue-check.csv">Download the comparisons</a> · <a href="{repo}REPLAY.md">Repeat the analysis</a></p>
  </details>
"""
