"""Show comparable participant counts and their limits on the research page."""

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Serious hip fractures in two knee pain trials. Trial 1, 0 of 189 on capsaicin and 1 of 136 on placebo. Trial 2, 1 of 184 and 0 of 140. Too few to infer protection."
EXAMPLES = [
    ["NCT03429049", "First knee pain trial · 1 year", "Hip Fracture", 0, 189, 1, 136],
    ["NCT03660943", "Second knee pain trial · 1 year", "Hip fracture", 1, 184, 0, 140],
]


def rows(f):
    with (HERE / f).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def verify():
    summary = next(r for r in rows("coverage.csv") if r["subset"] == "missing")
    if [
        int(summary[k]) for k in ("medicines", "serious", "current", "added", "either")
    ] != [168, 79, 25, 18, 29]:
        raise ValueError("Update coverage")
    source = rows("results.csv")
    data = []
    for n, heading, term, a, u, b, v in EXAMPLES:
        (r,) = [
            r
            for r in source
            if r["trial"] == n
            and r["endpoint"] == "serious term"
            and r["term"] == term
            and r["status"] == "compared"
        ]
        if [
            int(r[t])
            for t in ("drug_affected", "drug_n", "placebo_affected", "placebo_n")
        ] != [a, u, b, v]:
            raise ValueError("Check the example against the registry")
        data.append((heading, a, u, b, v))
    return data


def svg():
    out = [
        f"""<svg xmlns="http://www.w3.org/2000/svg" width="428" height="361" viewBox="0 0 428 361" role="img" aria-labelledby="t d">
<title id="t">People with a hip fracture</title><desc id="d">{ALT}</desc>
<rect width="428" height="361" rx="14" fill="#f5f7f4"/>
<g fill="#183638" font-size="17" font-family="system-ui,sans-serif">
<text x="19" y="34" font-weight="700" font-size="22">People with a hip fracture</text>"""
    ]
    for i, (heading, a, n, b, m) in enumerate(verify()):
        y = 70 + 121 * i
        out.append(f'<text x="20" y="{y}" font-weight="700">{heading}</text>')
        for j, (arm, x, total, colour) in enumerate(
            [("Capsaicin", a, n, "#14635f"), ("Placebo", b, m, "#654d83")]
        ):
            yy = y + 33 + 33 * j
            pct = 100 * x / total
            width = 142 * pct / 4
            out.append(
                f'<text x="20" y="{yy}">{arm}</text><rect x="128" y="{yy - 14}" width="{width:.3f}" height="16" fill="{colour}" rx="1.5"/>'
            )
            out.append(
                f'<text x="402" y="{yy}" text-anchor="end" font-size="16">{x}/{total} ({pct:.1f}%)</text>'
            )
        out.append(
            f'<line x1="128" y1="{y + 16}" x2="128" y2="{y + 72}" stroke="#59716c"/>'
        )
    out.append("""<path d="M20 163H408M20 284H408" stroke="#bccfc7"/><text x="20" y="314">Each trial had just one hip fracture.</text><text x="20" y="338">We can’t tell whether the drug helps.</text></g>
</svg>""")
    return "\n".join(out) + "\n"


def note(key):
    if key != "CHEMBL294199":
        return ""
    return '<span class="human-note"><a href="#trial-events">Two knee pain trials recorded one hip fracture each</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/trial_events/"
    return f"""
  <details id="trial-events">
    <summary>Can we learn from fractures in other trials?</summary>
    <p><strong>We found fracture reports for 18 more medicines.</strong> None came from a trial that listed osteoporosis or low bone mass. Two knee pain trials recorded one hip fracture each, on opposite sides. That’s too little to tell whether capsaicin protects bones.</p>
    <figure style="margin:1rem 0"><a href="trial-events.svg"><img src="trial-events.svg" alt="{ALT}" width="428" height="361" style="height:auto;width:100%;max-width:31rem"></a><figcaption>Two trials tested capsaicin injections for knee pain. We found a hip fracture in each study. The first was in the placebo group and the second was in the capsaicin group.</figcaption></figure>
    <p>One year of observation in each trial gave us only two reports of a serious hip fracture. A fracture after a fall and a fracture from major trauma can carry the same label. The reports can’t tell us who had fragile bones.</p>
    <p>We’d put a trial that recorded fractures after minor falls ahead of more comparisons of rare reports from unrelated studies.</p>
    <p><strong>What did we add?</strong> Of 168 medicines missing lab data, 79 had a comparison of serious events of any kind. 25 had a fracture of the hip, spine, wrist, radius or upper arm. Including earlier results takes the count from 11 to 29. These reports cannot tell us whether a drug works.</p>
    <p><a href="{repo}README.md">Read the comparison</a> · <a href="trial-events.csv">Look up all 329 medicines</a> · <a href="{repo}results.csv">Trial counts and intervals</a> · <a href="https://clinicaltrials.gov/study/NCT03660943?tab=results">Second trial record</a></p>
  </details>
"""
