"""Show the newly measured drugs separately from primary decisions, even offline."""

import csv
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALT = "Of 143 missing high-level tests, we recovered 100. Nine met the gene target. Two fit the blood estimate. Neither met the target again at a lower level."


@cache
def report():
    with (HERE / "medicines.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return {r["key"]: r for r in rows if r["group"] != "outside"}


def values():
    u = list(report().values())
    x = [r for r in u if r["group"] == "added"]
    have = [r for r in x if r["coverage"] == "Scored"]
    match = [r for r in have if r["gene_call"] == "Match"]
    fit = [r for r in match if r["blood"] == "Within lower estimate"]
    yes = [r for r in fit if r["old_match"] == "True"]
    counts = [len(x), len(have), len(match), len(fit), len(yes)]
    if (
        len(u) != 329
        or counts != [143, 100, 9, 2, 0]
        or {r["name"] for r in fit} != {"linezolid", "probenecid"}
        or any(r["old_match"] != "False" for r in fit)
    ):
        raise ValueError("Different second-lab comparison")
    return counts


def svg():
    total, have, hit, fit, both = values()
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="428" height="350" viewBox="0 0 428 350" role="img" aria-labelledby="t d">',
        f'<title id="t">The {total} missing tests</title><desc id="d">{ALT}</desc>',
        '<rect width="428" height="350" rx="14" fill="#f6f7f2"/>',
        '<g fill="#1d3332" font-family="system-ui,sans-serif" font-size="18">',
        f'<text x="18" y="34" font-size="22" font-weight="700">The {total} missing tests</text>',
        '<rect x="18" y="54" width="392" height="18" rx="3" fill="#ced5d6"/>',
        f'<rect x="18" y="54" width="{392 * have / total:.1f}" height="18" rx="3" fill="#266760"/>',
        f'<text x="18" y="98" fill="#18564e" font-weight="700">{have} recovered</text>',
        f'<text x="410" y="98" text-anchor="end">{total - have} still missing</text>',
        '<path d="M18 117H410" stroke="#bacac8"/>',
        f'<text x="18" y="149" font-weight="700">Of the {have} we recovered</text>',
    ]
    for i, (n, title) in enumerate(
        [
            (hit, "met the gene target"),
            (fit, "also fit the blood estimate"),
            (both, "also passed at a lower level"),
        ]
    ):
        y = 179 + 43 * i
        color = "#983917" if not n else "#1f625d"
        parts += [
            f'<circle cx="38" cy="{y}" r="17" fill="{color}"/>',
            f'<text x="38" y="{y + 7}" fill="#fff" text-anchor="middle" font-size="19" font-weight="700">{n}</text>',
            f'<text x="70" y="{y + 6}">{title}</text>',
        ]
    parts += [
        '<path d="M18 297H410" stroke="#bacac8"/>',
        '<text x="18" y="328" font-size="17">Both drugs missed every lower test.</text></g></svg>',
    ]
    return "\n".join(parts) + "\n"


def note(key):
    r = report().get(key)
    if not r:
        return ""
    if r["name"] in {"linezolid", "probenecid"}:
        why = "Only the new high level matched."
    elif r["name"] == "secnidazole":
        why = "The new test missed at a second level."
    elif r["name"] in {"azacitidine", "alpelisib"}:
        why = "Too few genes in the second lab."
    elif r["repeat"] == "1":
        why = "Both labs saw a signal above the blood estimate."
    elif r["group"] == "added" and r["coverage"] == "Scored":
        if r["gene_call"] == "Match":
            why = "New gene match. " + (
                "Above the blood estimate."
                if r["blood"] == "Above estimate"
                else "Blood level unknown."
            )
        else:
            why = "The new high-level test missed."
    else:
        return ""
    return f'<span class="human-note"><a href="#second-lab">{why}</a></span>'


def section(url):
    repo = url + "/blob/main/research/treatment/reframe/"
    return f"""
  <details id="second-lab">
    <summary>What did 100 new gene tests tell us?</summary>
    <p><strong>No new treatment lead.</strong> Linezolid and probenecid met the gene target at a level that could fit the blood estimates. Both missed at every lower level tested. Neither result shows that a drug prevents fractures.</p>
    <figure style="margin:1rem 0"><a href="second-lab.svg"><img src="second-lab.svg" alt="{ALT}" width="428" height="350" style="height:auto;width:100%;max-width:31rem"></a><figcaption>We found results for 135 of 143 missing tests. Only 100 measured enough genes. The remaining 43 include 35 partial results and 8 drugs we could not match.</figcaption></figure>
    <p><strong>Secnidazole missed.</strong> We had one promising reading. Another lab tested a higher level within our blood estimate. This time the drug fell short on both gene patterns.</p>
    <p><strong>Did azacitidine hold up?</strong> We still can’t tell. The new lab reported 561 of 958 genes. Our minimum was 863. We tried that shorter test on drugs with known results. It missed 13 of 43 signals and produced 14 false alarms.</p>
    <p>These were 24-hour tests in leukemia cells. We used a different way to read gene activity. The original totals stay separate so that a single extra reading cannot count as two reliable tests.</p>
    <p><a href="{repo}README.md">See the nine matches</a> · <a href="second-lab.csv">Download the drug results (CSV)</a> · <a href="{repo}MODELS.md">Which model did best?</a></p>
  </details>"""
