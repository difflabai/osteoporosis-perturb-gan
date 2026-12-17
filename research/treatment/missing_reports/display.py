"""Separate a change in one measurement from benefit in daily life."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Density at one wrist site increased by 3.6% relative to placebo at 20 weeks. No clear change at the femoral neck. The two-year total hip result is missing."
ROWS = [
    ["Wrist", "+3.6%", "At one site, 20 weeks"],
    ["Upper thigh", "No clear change", "Femoral neck, 20 weeks"],
    ["Total hip", "Result missing", "Separate trial, 2 years"],
]
COUNTS = [882, 34, 13, 18, 8, 1, 1, 13, 14, 5, 18, 0]


def read(f):
    with (HERE / (f + ".csv")).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify():
    trials = read("trials")
    links = read("links")
    a = {r["group"]: r for r in read("coverage")}
    actual = [
        len(read("directory")),
        len({r["trial"] for r in read("matches")}),
        len({r["trial"] for r in links}),
        len({r["pmid"] for r in links}),
        len(trials),
        sum(int(r["used"]) for r in trials),
        *(int(a["ALL"][k]) for k in ("comparison", "prior_main", "after_main")),
        int(a["PLANNED"]["medicines"]),
        int(a["DISPUTED"]["medicines"]),
        sum(int(r["used"]) for r in trials if r["source_linked"] == "0"),
    ]
    if actual != COUNTS or int(a["PLANNED"]["comparison"]):
        raise ValueError(actual)


def svg():
    verify()
    body = []
    for i, (q, value, note) in enumerate(ROWS):
        y = 76 + 62 * i
        body.append(
            f'<path d="M20 {y - 27}H408" stroke="#b8c9c6"/><text x="20" y="{y}" font-weight="600">{q}</text><text x="408" y="{y}" font-weight="700" text-anchor="end">{value}</text><text x="408" y="{y + 22}" text-anchor="end" font-size="16" fill="#394f5a">{note}</text>'
        )
    rows = "".join(body)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="304" viewBox="0 0 428 304" role="img" aria-labelledby="t d">
<title id="t">Atenolol and bone density</title><desc id="d">{ALT}</desc>
<rect width="428" height="304" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="19" font-family="system-ui,sans-serif">
<text x="20" y="33" font-size="22" font-weight="700">Atenolol and bone density</text>
{rows}
<path d="M20 236H408" stroke="#b8c9c6"/>
<g font-size="17"><text x="20" y="263">Atenolol versus placebo</text><text x="20" y="286">No answer yet on fractures</text></g>
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/missing_reports/"
    return f"""
  <details id="missing-reports">
    <summary>Did atenolol protect the hip?</summary>
    <p><strong>Atenolol improved bone density at one wrist site.</strong> We found a two-year hip study in 420 women, but couldn’t verify its results. Whether atenolol prevents fractures remains unknown.</p>
    <p>We looked up the individual drugs after a study of bisoprolol raised a question about related medicines. Atenolol gained its first bone density comparison in our main table. It had fallen short in our lab screen.</p>
    <figure style="margin:1rem 0"><a href="missing-reports.svg"><img src="missing-reports.svg" alt="{ALT}" width="428" height="304" style="height:auto;width:100%;max-width:31rem"></a><figcaption>In the 20-week study of postmenopausal women, bone density improved at one wrist site. There was no clear benefit at the top of the thigh bone or the spine. Four of 30 people who started atenolol could not tolerate it, compared with none of 31 on placebo.</figcaption></figure>
    <p>The larger study measured a different site over a longer time. The hip result is the next piece of evidence to look for. No comparison here filled a gap for the five drugs awaiting a lab check.</p>
    <p>We checked 8 trial records without results tables. Published reports gave us one usable comparison. None fills a gap in the lab data.</p>
    <p><a href="https://www.jci.org/articles/view/122151">Study report</a> · <a href="https://clinicaltrials.gov/study/NCT04905277">Hip study</a> · <a href="{repo}README.md">How we checked</a> · <a href="missing-reports.csv">All 8 decisions</a> · <a href="{repo}coverage.csv">Model lists</a></p>
  </details>
"""
