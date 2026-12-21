"""Separate a change in one measurement from benefit in daily life."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Total hip density with atenolol was higher than with placebo at six months. There was no clear difference at two years. The effect on fractures remains unknown."
ROWS = [
    ["6 months", "Higher with atenolol", "Total hip density"],
    ["2 years", "No clear difference", "Total hip density, primary outcome"],
    ["Fractures", "Unknown", "No counts in the abstract"],
]
COUNTS = [882, 34, 13, 18, 8, 2, 1, 13, 14, 5, 18, 1]


def read(f):
    with (HERE / (f + ".csv")).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


def screen():
    import gzip

    def rows(f):
        p = HERE.parent / "current_v17" / f
        with (
            gzip.open(p, "rt", encoding="utf8", newline="")
            if p.suffix == ".gz"
            else p.open(encoding="utf8", newline="")
        ) as stream:
            return list(csv.DictReader(stream))

    key = "CHEMBL24"
    drugs = rows("more_levels/review.csv")
    (drug,) = (r for r in drugs if r["key"] == key)
    if len(drugs) != 161 or [
        int(drug[m + " rank"])
        for m in ("direct", "generated", "CellGemma direct", "CellGemma generated")
    ] != [111, 112, 33, 34]:
        raise ValueError("Check atenolol ranks")
    if [
        drug[k]
        for k in ("name", "growth_clear", "joint_repeat", "later_pass", "follow")
    ] != ["atenolol", "True", "False", "False", "False"]:
        raise ValueError("Check atenolol follow-up")
    plates = [r for r in rows("repeated/plates.csv.gz") if r["key"] == key]
    predicted = [r for r in rows("more_levels/predictions.csv") if r["key"] == key]
    (cutoff,) = (
        float(r["cut"])
        for r in rows("repeated/cutoffs.csv")
        if r["method"] == "generated"
    )
    scores = []
    for side in ("low", "high"):
        (row,) = (r for r in predicted if r["side"] == side)
        values = [float(row["generated"])]
        for which in ("first", "later"):
            (value,) = (
                float(r["generated"])
                for r in plates
                if r["role"] == which and r["pert_dose"] == row["pert_dose"]
            )
            values.append(value)
        if max(values[1:]) >= cutoff:
            raise ValueError("A measured score cleared the threshold")
        scores.append(
            [round(float(row["pert_dose"]), 2), *[round(v, 3) for v in values]]
        )
    if (
        scores != [[1.11, 0.162, 0.025, 0.014], [3.33, 0.073, -0.029, -0.012]]
        or round(cutoff, 3) != 0.126
    ):
        raise ValueError(scores)


def verify():
    screen()
    trials = read("updated/trials")
    links = read("links")
    a = {r["group"]: r for r in read("updated/coverage")}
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
<g font-size="17"><text x="20" y="263">Atenolol versus placebo</text><text x="20" y="286">420 postmenopausal women</text></g>
</g></svg>
"""


def section(url):
    repo = url + "/blob/main/research/treatment/missing_reports/"
    return f"""
  <details id="missing-reports">
    <summary>Did atenolol protect the hip?</summary>
    <p><strong>No clear benefit at two years.</strong> Our gene test gave us little reason to pursue atenolol. It ranked 112th of 161 drugs with ParticleGAN and 34th when we used CellGemma predictions with ParticleGAN. The response fell short on repeat testing at both concentrations.</p>
    <figure style="margin:1rem 0"><a href="missing-reports.svg"><img src="missing-reports.svg" alt="{ALT}" width="428" height="304" style="height:auto;width:100%;max-width:31rem"></a><figcaption>In a separate trial of 420 postmenopausal women, total hip density was higher with atenolol at six months. Both groups then lost bone. The difference was no longer statistically clear at two years.</figcaption></figure>
    <p>We traced this result to a conference report. Its authors, sites and study details match the hip trial. It omits the trial number and gives no fracture counts. A smaller study found a gain at one wrist site. Four of 30 people who started atenolol in that study could not tolerate it, compared with none of 31 on placebo.</p>
    <p>That gives us two studies of the same drug among eight trial records without results tables. Neither can tell us whether atenolol prevents fractures.</p>
    <p><a href="{repo}README.md">Our comparison</a> · <a href="https://academic.oup.com/jbmr/article/41/Supplement_1/i1/9022273">Hip report (SAT-037)</a> · <a href="https://clinicaltrials.gov/study/NCT04905277">Trial record</a> · <a href="https://www.jci.org/articles/view/122151">Wrist study</a> · <a href="missing-reports.csv">All 8 decisions</a></p>
  </details>
"""
