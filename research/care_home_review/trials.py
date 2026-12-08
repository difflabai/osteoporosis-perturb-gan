"""Extract randomized treatment outcomes independently of the Canadian risk model."""

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

import pandas as pd
from source import table


def document(folder, name, url, sha):
    path = folder / name
    if not path.exists():
        with urlopen(url, timeout=30) as response:
            data = response.read()
        assert hashlib.sha256(data).hexdigest() == sha
        path.write_bytes(data)
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == sha
    return data


def extract(folder, write):
    folder.mkdir(parents=True, exist_ok=True)
    reg = json.loads(
        document(
            folder,
            "zest.json",
            "https://clinicaltrials.gov/api/v2/studies/NCT02589600",
            "53a9b0c62ce2a8c207b91961894fcd624dd1e7a629460a6753a7ebc1a70b2a9f",
        )
    )
    results = reg["resultsSection"]
    (endpoint,) = results["outcomeMeasuresModule"]["outcomeMeasures"]
    assert (
        endpoint["type"] == "PRIMARY"
        and endpoint["unitOfMeasure"] == "Fractures per person-year"
    )
    assert [x["title"] for x in endpoint["groups"]] == [
        "Active Medication Group",
        "Placebo Group",
    ]
    rates = {
        m["groupId"]: float(m["value"])
        for m in endpoint["classes"][0]["categories"][0]["measurements"]
    }
    (rr,) = endpoint["analyses"]
    rows = [
        (
            "ZEST II",
            "all nontraumatic fractures",
            "rates per person-year",
            rates["OG000"],
            rates["OG001"],
            "incidence rate ratio",
            float(rr["paramValue"]),
            float(rr["ciLowerLimit"]),
            float(rr["ciUpperLimit"]),
        )
    ]
    ae = results["adverseEventsModule"]
    groups = sorted(ae["eventGroups"], key=lambda g: g["id"])
    assert [x["title"] for x in groups] == ["Active Medication Group", "Placebo Group"]
    (hip,) = [x for x in ae["seriousEvents"] if x["term"].lower() == "hip fracture"]
    hip_rows = sorted(hip["stats"], key=lambda x: x["groupId"])
    assert (
        [x["numAtRisk"] for x in hip_rows]
        == [g["deathsNumAtRisk"] for g in groups]
        == [154, 156]
    )
    for label, counts in [
        ("serious hip fracture", [x["numAffected"] for x in hip_rows]),
        ("deaths", [g["deathsNumAffected"] for g in groups]),
    ]:
        rows.append(
            ("ZEST II", label, "people (154 vs 156)", *counts, None, None, None, None)
        )
    trial = ET.fromstring(
        document(
            folder,
            "dairy.xml",
            "https://pmc-oa-opendata.s3.amazonaws.com/PMC8527562.1/PMC8527562.1.xml",
            "710789ced1d8528a143958c8d59df84c0a373a692d2522a31ba6783cd994d453",
        )
    )
    abstract = " ".join(
        " ".join("".join(p.itertext()).split()) for p in trial.findall(".//abstract//p")
    )
    for outcome in ["all fractures", "hip fractures"]:
        match = re.search(
            outcome
            + r" \((\d+) v (\d+); (?:hazard ratio )?([\d.]+), (?:95% confidence interval )?([\d.]+) to ([\d.]+);",
            abstract,
        )
        a, b, ratio, lo, hi = match.groups()
        rows.append(
            (
                "residential dairy",
                outcome,
                "reported fractures",
                int(a),
                int(b),
                "hazard ratio",
                float(ratio),
                float(lo),
                float(hi),
            )
        )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "study",
                "outcome",
                "unit",
                "active",
                "control",
                "effect_measure",
                "estimate",
                "lower_95",
                "upper_95",
            ],
        ),
        "randomized.csv",
        write,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--write", action="store_true")
    a = cli.parse_args()
    extract(a.folder, a.write)
