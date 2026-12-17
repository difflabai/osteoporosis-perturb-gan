"""Display multiple nominal amounts and their single shared control."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "People with reported hip fracture in the first trial, 1 of 116 on placebo, 0 of 73 at 2 mg and 1 of 153 at 3 mg. Femoral neck fracture in the second, 0 of 149 on placebo, 1 of 112 at 1 mg and 1 of 149 at 2 mg."
EXAMPLES = [
    [
        "NCT03548584",
        "First trial · hip",
        "serious term",
        "Hip fracture",
        ["Placebo", "2 mg", "3 mg"],
        [1, 0, 1],
        [116, 73, 153],
    ],
    [
        "NCT03620981",
        "Second trial · femoral neck",
        "serious term",
        "Femoral neck fracture",
        ["Placebo", "1 mg", "2 mg"],
        [0, 1, 1],
        [149, 112, 149],
    ],
]


def table(f):
    with (HERE / f).open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def check():
    z = next(t for t in table("coverage.csv") if t["panel"] == "missing")
    if [
        int(z[k]) for k in ["n", "any_total", "gain_total", "either_total", "all_terms"]
    ] != [168, 27, 1, 80, 33]:
        raise ValueError("Check the new counts")
    groups = table("arms.csv")
    data = table("counts.csv")
    for n, label, kind, term, levels, counts, totals in EXAMPLES:
        g = [r for r in groups if r["trial"] == n]
        values = [
            r
            for r in data
            if r["trial"] == n and r["endpoint"] == kind and r["term"] == term
        ]
        assert [v["group"] for v in values] == [r["group"] for r in g]
        assert [int(v["affected"]) for v in values] == counts and [
            int(v["at_risk"]) for v in values
        ] == totals
        assert ["Placebo" if not r["mg"] else r["mg"] + " mg" for r in g] == levels


def svg():
    check()
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="429" viewBox="0 0 428 429" role="img" aria-labelledby="t d">
<title id="t">Brexpiprazole and fractures</title><desc id="d">{ALT}</desc>
<rect width="428" height="429" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="20" y="34" font-weight="700" font-size="22">People with a reported fracture</text>"""
    ]
    for i, (_, label, _, _, arms, counts, totals) in enumerate(EXAMPLES):
        y = 70 + i * 158
        out.append(f'<text x="20" y="{y}" font-weight="700">{label}</text>')
        for j, (arm, x, n) in enumerate(zip(arms, counts, totals)):
            yy = y + 34 + j * 34
            pct = 100 * x / n
            w = 155 * pct / 1.4
            colour = "#195f5a" if j else "#654d83"
            out.append(
                f'<text x="20" y="{yy}">{arm}</text><rect x="112" y="{yy - 14}" width="{w:.3f}" height="16" fill="{colour}" rx="1.5"/>'
            )
            out.append(
                f'<text x="404" y="{yy}" text-anchor="end" font-size="16">{x} of {n} ({pct:.1f}%)</text>'
            )
        out.append(
            f'<line x1="112" x2="112" y1="{y + 17}" y2="{y + 107}" stroke="#59716c"/><path d="M20 {y + 121}H406" stroke="#a7c0b6"/>'
        )
    out.append("""<text x="20" y="386">Each trial had just two people with</text>
<text x="20" y="410">this type of fracture. Too few to tell.</text></g></svg>""")
    return "\n".join(out) + "\n"


def note(key):
    if key != "CHEMBL2105760":
        return ""
    return '<span class="human-note"><a href="#shared-placebo">Fracture reports at two doses</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/shared_placebo/"
    return f"""
  <details id="shared-placebo">
    <summary>Did either dose of brexpiprazole prevent fractures?</summary>
    <p><strong>We found fracture reports for two ParticleGAN picks.</strong> The trials recorded too few fractures to tell if brexpiprazole or nilotinib protects bones. Both drugs still lack the lab results we need.</p>
    <figure style="margin:1rem 0"><a href="shared-placebo.svg"><img src="shared-placebo.svg" alt="{ALT}" width="428" height="429" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Each study had two people with the selected fracture. One studied 2 and 3 mg. The other studied 1 and 2 mg. Neither can establish a protective dose.</figcaption></figure>
    <p>In the first trial, one person at the higher dose and one on placebo had a reported hip fracture. In the second trial, one person at each dose had a fracture at the top of the thigh bone. Neither trial selected people for osteoporosis.</p>
    <p>Neither drug moves up our list. The next useful evidence would count fractures after minor falls and show how well people could keep moving.</p>
    <p>We checked studies with several drug amounts and one placebo group. This took us from 79 to 80 of the 168 incomplete medicines with overall serious event counts we could compare. We now have a selected fracture report for 33. The missing lab results stay open.</p>
    <p><a href="{repo}README.md">Check the differences</a> · <a href="shared-placebo.csv">All 329 medicines</a> · <a href="{repo}results.csv">Every comparison</a> · <a href="https://pubmed.ncbi.nlm.nih.gov/37930669/">First trial</a></p>
  </details>
"""
