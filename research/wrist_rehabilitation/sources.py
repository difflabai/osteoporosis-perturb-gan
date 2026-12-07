"""Verify the paper's outcome tables and the registered enrollment and timing."""

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

from data import ROOT, record

PAPER = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12125848.1/PMC12125848.1.xml"
REGISTRY = "https://clinicaltrials.gov/api/v2/studies/NCT06811480"
MEASURES = ["position", "dash", "extension", "flexion", "pain"]


def cells(row):
    return [" ".join("".join(field.itertext()).split()) for field in row]


def mean_sd(cell):
    match = re.fullmatch(r"(-?[\d.]+)\s*±\s*([\d.]+)", cell)
    if not match:
        raise ValueError(f"Unexpected estimate {cell}")
    return [float(v) for v in match.groups()]


def source_reading(raw, registry):
    paper = ET.fromstring(raw)
    table1 = paper.find('.//table-wrap[@id="Tab1"]')
    table2 = paper.find('.//table-wrap[@id="Tab2"]')
    prepost = [
        cells(tr)
        for tr in table1.findall(".//tr")
        if any(
            "physiotherapy group" in t or "kinetic chain group" in t for t in cells(tr)
        )
    ]
    changes = [
        cells(tr)
        for tr in table2.findall(".//tr")[1:]
        if any("±" in t for t in cells(tr)[1:3])
    ]
    if (
        len(prepost) != 10
        or len(changes) != 5
        or [c[0].split("/")[0] for c in changes]
        != ["JPS", "DASH", "ROM", "ROM", "VAS-Activity"]
    ):
        raise ValueError("Trial tables changed")
    reported = {}
    for i, measure in enumerate(MEASURES):
        reported[measure] = []
        for arm, name in enumerate(
            ("Conventional physiotherapy group", "Closed kinetic chain group")
        ):
            row = prepost[2 * i + arm]
            j = row.index(name)
            reported[measure].append(
                [mean_sd(row[j + 1]), mean_sd(row[j + 2]), mean_sd(changes[i][1 + arm])]
            )
    p = json.loads(registry)["protocolSection"]
    timing = {
        k: p["statusModule"][k]["date"]
        for k in (
            "startDateStruct",
            "primaryCompletionDateStruct",
            "completionDateStruct",
            "studyFirstPostDateStruct",
        )
    }
    return {
        "published_baseline_final_improvement_mean_sd": reported,
        "registry_enrollment": p["designModule"]["enrollmentInfo"],
        "registry_dates": timing,
        "registered_dash_time": next(
            v["timeFrame"]
            for v in p["outcomesModule"]["secondaryOutcomes"]
            if "DASH" in v["measure"]
        ),
        "article_received": "-".join(
            paper.find(f'.//history/date[@date-type="received"]/{k}').text.zfill(2)
            for k in ("year", "month", "day")
        ),
    }


def get(url):
    with urlopen(url, timeout=30) as response:
        return response.read()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper", type=Path)
    parser.add_argument("--registry", type=Path)
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    result = source_reading(
        a.paper.read_bytes() if a.paper else get(PAPER),
        a.registry.read_bytes() if a.registry else get(REGISTRY),
    )
    record(ROOT / "published.json", result, a.write)
