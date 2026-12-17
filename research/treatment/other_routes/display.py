"""Show the number of observed readings and keep the denominators explicit."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Tirbanibulin missed in both readings at the higher level and the one available reading at the lower level."
EXAMPLES = [
    ["Higher level", "CHEMBL571546", 2, 0],
    ["Lower level", "CHEMBL571546", 1, 0],
]


def table(f):
    with (HERE / f).open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def check():
    s = table("screen.csv")
    if (
        len(s) != 50
        or sum(t["status"] == "Screened" for t in s) != 50
        or len(table("medicines.csv")) != 18
    ):
        raise ValueError("Check coverage")
    p = table("plates.csv")
    for i, (_, k, den, num) in enumerate(EXAMPLES):
        if k == "CHEMBL1140" and i == 0:
            (z,) = table("visits.csv")
            assert (den, num) == (int(z["csf_available"]), int(z["csf_measurable"]))
            continue
        a = [r for r in p if r["key"] == k]
        if EXAMPLES[0][0] == "Higher level":
            levels = sorted({float(r["level"]) for r in a}, reverse=True)
            assert len(levels) == 2
            a = [r for r in a if float(r["level"]) == levels[i]]
        assert len(a) == den
        assert (
            sum(int(r["hit"]) for r in a)
            == sum(int(r["particle_hit"]) for r in a)
            == num
        )


def svg():
    check()
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="245" viewBox="0 0 428 245" role="img" aria-labelledby="t d">
<title id="t">Tirbanibulin at two lower levels</title><desc id="d">{ALT}</desc>
<rect width="428" height="245" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="19" y="35" font-weight="700" font-size="21">Tirbanibulin at two lower levels</text>"""
    ]
    for i, (label, _, n, hits) in enumerate(EXAMPLES):
        y = 74 + i * 76
        out.append(
            f'<text x="20" y="{y}" font-weight="600">{label}</text><text x="407" y="{y}" font-weight="700" text-anchor="end">{hits} of {n}</text>'
        )
        for j in range(n):
            fill = "#12675e" if j < hits else "#ffffff"
            edge = "#12675e" if j < hits else "#728080"
            out.append(
                f'<circle cx="{28 + 20 * j}" cy="{y + 24}" r="7" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
            )
    out.append(
        """<path d="M20 203H407" stroke="#cad7d4"/><text x="20" y="229" font-size="16">The lower test still needs a second reading.</text></g></svg>"""
    )
    return "\n".join(out) + "\n"


def note(key):
    if key != "CHEMBL571546":
        return ""
    return '<span class="human-note"><a href="#other-routes">Tirbanibulin at lower levels</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/other_routes/"
    return f"""
  <details id="other-routes">
    <summary>Did tirbanibulin hold up at lower levels?</summary>
    <p><strong>Tirbanibulin missed at both lower levels.</strong> It had looked promising in two labs at a high level. Three readings from lower levels all missed. We have just one reading at the lowest level.</p>
    <figure style="margin:1rem 0"><a href="other-routes.svg"><img src="other-routes.svg" alt="{ALT}" width="428" height="245" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Each circle is one drug level on a lab plate. Neither plate at the higher of these two levels met the target. We still need a repeat at the lower level.</figcaption></figure>
    <p>The listed skin treatment gave us no levels we could check. An oral form tested in cancer studies let us compare two levels in the individual lab data. The trial reported side effects that limited dosing. These estimates do not show what could safely reach bone.</p>
    <p>The combined score at the higher level missed the cutoff by just 0.00003. The lower level was far below it. Melatonin also missed on all five readings at the levels we could compare. These are leukemia cells. The results cannot tell us whether a drug prevents fractures.</p>
    <p>We found 50 other records for 18 drugs. Even allowing all the drug in blood to count as active, only ten had two levels in the individual lab records. None matched the target at both.</p>
    <p><a href="{repo}README.md">How we checked</a> · <a href="other-routes.csv">All 18 medicines</a> · <a href="{repo}plates.csv">Plate results</a> · <a href="{repo}groups.csv">Human groups and sources</a> · <a href="{repo}pairs.csv">Each pair</a></p>
  </details>
"""
