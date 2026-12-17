"""Count each pair once across exact and exposure-matched comparisons."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTS = [663, 591, 1254]
ALT = "We could compare 663 pairs at the same concentration and 591 additional pairs at similar fractions of each drug’s estimated peak, for 1254 distinct pairs."


def verify():
    with (HERE / "panels.csv").open(encoding="utf-8", newline="") as f:
        t = {
            r["scope"]: int(r["eligible"])
            for r in csv.DictReader(f)
            if r["panel"] == "All"
        }
    if [t["Exact"], t["New"], t["Exact"] + t["New"]] != COUNTS or t["Primary"] != 1021:
        raise ValueError("Counts changed")


def svg():
    verify()
    old, new, total = COUNTS
    split = round(386 * old / total, 1)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="234" viewBox="0 0 428 234" role="img" aria-labelledby="t d">
<title id="t">How many pairs can we check?</title><desc id="d">{ALT}</desc>
<rect width="428" height="234" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="20" y="35" font-size="22" font-weight="700">How many pairs can we check?</text>
<path d="M21 68h{split}" stroke="#516d7c" stroke-width="24"/><path d="M{21 + split} 68H407" stroke="#167466" stroke-width="24"/>
<rect x="21" y="103" width="14" height="14" rx="3" fill="#516d7c"/><text x="46" y="116">At the same concentration</text><text x="407" y="116" text-anchor="end">{old:,}</text>
<rect x="21" y="141" width="14" height="14" rx="3" fill="#167466"/><text x="46" y="154">Extra pairs using blood levels</text><text x="407" y="154" text-anchor="end" font-weight="700" fill="#12675e">+{new:,}</text>
<path d="M21 177H407" stroke="#c0cecb"/><text x="21" y="209" font-size="20" font-weight="700">Distinct pairs</text><text x="407" y="209" text-anchor="end" font-size="22" font-weight="700">{total:,}</text>
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/blood_bands/"
    return f"""
  <details id="blood-bands">
    <summary>Did we find more comparisons near likely blood levels?</summary>
    <p><strong>We could compare 591 more drug pairs.</strong> Among the clearest new pairs, only pralatrexate reached the gene target on a repeat test. Other tests found poor cell growth. We’d set it aside.</p>
    <p>One drug might reach a much lower level in blood than another. We compared measured gene changes at similar fractions of each drug’s estimated peak. Then we checked whether the drug with the higher gene score came out ahead again.</p>
    <figure style="margin:1rem 0"><a href="blood-bands.svg"><img src="blood-bands.svg" alt="{ALT}" width="428" height="234" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Each pair counts once, even if we could compare it both ways. One drug can appear in many pairs. The measurements come from lab cells.</figcaption></figure>
    <p>We matched 48 medicines in 1,021 pairs. Among the 148 clearest new comparisons, the order repeated 78% of the time. After excluding every pair with a growth warning in the other screens and choosing the clearest quarter again, it fell to 66%.</p><p>Pralatrexate’s two gene levels shared one growth check. At the same nearby concentration two runs reported 86% and 21% of control. Two other screens raised warnings near the higher gene level. These tests cannot show fewer fractures.</p><p>We found 366 new pairs without a recorded warning. Among the 92 with the biggest differences, neither drug met the gene target on the repeat plate. Missing growth readings still matter.</p>
    <p><a href="{repo}README.md">Read the results</a> · <a href="blood-bands.csv">Look up a pair</a> · <a href="{repo}levels.csv">Gene readings</a> · <a href="{repo}growth_sources.csv">Growth checks</a></p>
  </details>
"""
