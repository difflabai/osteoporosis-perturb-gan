"""Show participant counts and rates, keeping scans and fractures separate."""

import csv
import json
from pathlib import Path

from .comparators_chart import GRAY, INK, OCHRE, TEAL, Canvas

P = Path(__file__).parent / "pressure"


def render():
    with (P / "terms.csv").open(encoding="utf8", newline="") as f:
        (row,) = [
            r
            for r in csv.DictReader(f)
            if r["trial"] == "NCT00170950" and r["term"] == "Hip fracture"
        ]
    what = json.loads((P / "interpretation.json").read_text())
    with (P / "survey.csv").open(encoding="utf8", newline="") as f:
        tests = {
            r["source"]: r for r in csv.DictReader(f) if r["second"] == "amlodipine"
        }
    me, nh = tests["MEPS"], tests["NHANES"]
    if (
        what["generated_joint"]["choice"] != "amlodipine"
        or what["generated_joint"]["grade"] != "unknown"
        or float(nh["holm"]) < 0.05
        or float(me["holm"]) < 0.05
    ):
        raise ValueError("Update the clinical interpretation")
    title = "Who had a hip fracture?"
    alt = (
        "Serious events in the ACCOMPLISH trial. "
        + " ".join(
            f"{k.upper() if k == 'hctz' else k.title()} {row[k]} of {row['n_' + k]}."
            for k in ("hctz", "amlodipine")
        )
        + " Unclear difference. Two separate surveys found higher bone density with HCTZ and no clear fracture advantage."
    )
    c = Canvas(498, title, alt)
    c.text(20, 34, "Blood pressure treatment   /   Bone health", 20, 700, TEAL)
    c.text(20, 75, title, 28, 700)
    c.text(20, 105, "Both groups also received benazepril.", 20, 400, GRAY)
    c.text(20, 143, "Drug added", 18, 700, GRAY)
    c.text(300, 143, "People affected", 18, 700, GRAY, True)
    c.text(465, 143, "Per 1,000", 18, 700, GRAY, True)
    c.rule(156)
    for i, k in enumerate(("hctz", "amlodipine")):
        top = 188 + 72 * i
        cases, total = int(row[k]), int(row["n_" + k])
        rate = 1000 * cases / total
        if rate > 5:
            raise ValueError("Enlarge axis")
        color = TEAL if not i else INK
        c.text(20, top, "HCTZ" if not i else "Amlodipine", 20, 700, color)
        c.text(
            20,
            top + 23,
            "Class prediction" if not i else "Our model’s pick",
            16,
            500,
            GRAY,
        )
        c.text(300, top, f"{cases} of {total:,}", 20, 700, INK, True)
        c.parts.append(
            f'<rect x="220" y="{top + 11}" height="12" width="{rate * 32:.2f}" rx="4" fill="{color}"/>'
        )
        c.text(465, top + 8, f"{rate:.2f}", 24, 700, color, True)
    c.rule(305)
    c.text(20, 338, "Too few fractures to tell which was better.", 21, 700, OCHRE)
    c.text(20, 378, "In two separate US surveys, HCTZ users had", 19, 400, GRAY)
    c.text(
        20,
        404,
        f"{float(nh['difference']):.3f} g/cm² higher hip bone density and",
        19,
        400,
        GRAY,
    )
    c.text(
        20,
        430,
        f"{float(me['difference']):.2f} more fracture records per 100 people.",
        19,
        400,
        GRAY,
    )
    c.text(20, 467, "Both comparisons remain uncertain.", 20, 700, INK)
    return c.finish()
