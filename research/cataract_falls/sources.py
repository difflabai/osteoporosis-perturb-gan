"""Replay first-eye counts and Australian cohort estimates from published documents."""

import argparse
import csv
import json
import re
import subprocess
from pathlib import Path

from bs4 import BeautifulSoup
from forecast import ROOT, archive
from lxml import etree

PMC = "https://pmc.ncbi.nlm.nih.gov/articles/"
S3 = "https://pmc-oa-opendata.s3.amazonaws.com/PMC9546129.1/PMC9546129.1."
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:"
FILES = {
    "first.html": PMC + "PMC1772474/",
    "economic.html": PMC + "PMC2095519/",
    "cohort.xml": S3 + "xml",
    "cohort.pdf": S3 + "pdf",
    "second_meta.json": EPMC + "16364936&resultType=core&format=json",
    "dutch.json": EPMC + "37201546&resultType=core&format=json",
}


def text(node):
    return " ".join("".join(node.itertext()).split())


def digits(c):
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", c)]


def data(cache):
    first = BeautifulSoup((cache / "first.html").read_bytes(), "lxml").get_text(
        " ", strip=True
    )
    first = " ".join(first.split())
    assert "352 falls were recorded among 145 participants" in first
    assert "76 (49%) expedited patients fell compared with 69 (45%)" in first
    assert (
        "Twenty eight (18%) expedited patients fell twice or more, compared with 38 (25%)"
        in first
    )
    assert (
        "Four participants (3%) in the operated group had a fracture" in first
        and "compared with 12 (8%) in the control group" in first
    )
    assert (
        "1.00/1000 patient days in the operated group and 1.52/1000 patient days in the control group"
        in first
    )
    eco = BeautifulSoup((cache / "economic.html").read_bytes(), "lxml").get_text(
        " ", strip=True
    )
    assert (
        "0.934 (0.122) for operated participants and 1.390 (0.296) for the control group"
        in eco
    )
    with (ROOT / "development.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert [
        [int(r[k]) for k in ("n", "zero", "one", "recurrent", "fracture")] for r in rows
    ] == [[152, 83, 31, 38, 12], [154, 78, 48, 28, 4]]
    assert [float(r["mean_falls"]) for r in rows] == [1.390, 0.934]

    def abstract(key):
        d = json.loads((cache / (key + ".json")).read_text())["resultList"]["result"][0]
        return BeautifulSoup(d["abstractText"], "lxml").get_text(" ", strip=True)

    second = abstract("second_meta")
    assert (
        "239 women" in second and "48 (40%)" in second and "Forty-one (34%)" in second
    )
    assert "22 (18%)" in second and "0.39, 1.19" in second
    nl = abstract("dutch").replace("·", ".")
    for v in ["404 of 417", "407 of 417", "865 patients", "endophthalmitis"]:
        assert v in nl.lower()
    cohort = etree.parse(cache / "cohort.xml")
    table = cohort.xpath('//table-wrap[@id="jats-table-wrap-3"]')[0]
    rows = [[text(c) for c in r] for r in table.xpath(".//tr")]

    def row(label):
        (v,) = [r[1:] for r in rows if r[0] == label]
        return v

    def first_value(label):
        return [digits(c)[0] for c in row(label)]

    mean_label = "Falls during study period, mean number (SD)"
    period_counts = row("Participants")
    pdf = subprocess.run(
        ["pdftotext", "-layout", str(cache / "cohort.pdf"), "-"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    assert re.search(r"More than two falls\s+62 \(15%\)\s+42 \(12%\)\s+7 \(4%\)", pdf)
    assert re.search(r"0\.80 \(2\.19\)\s+0\.67 \(1\.67\)\s+0\.21 \(0\.54\)", pdf)
    alltext = text(cohort.getroot())
    subset = re.search(
        r"118 participants who underwent second eye surgery and participated in all follow.ups, (.*?)\(Box",
        alltext,
    ).group(1)
    values = re.findall(
        r"([\d.]+) (?:falls per year )?\(95% CI, ([\d.]+).([\d.]+)\)", subset
    )
    assert len(values) == 3
    idx = next(i for i, r in enumerate(rows) if r[0] == mean_label)
    return {
        "participants": list(map(int, period_counts)),
        "fallers": list(
            map(int, first_value("Falls during study period (participants)"))
        ),
        "reported_more_than_two": list(map(int, first_value("More than two falls"))),
        "mean_sd": [digits(c) for c in row(mean_label)],
        "maximum": [int(digits(c)[1]) for c in rows[idx + 1][1:]],
        "observation_days": first_value("Observation period (days), mean (SD)"),
        "annual_adjusted": [
            digits(c) for c in row("Annual incidence, age‐ and sex‐adjusted (95% CI)")
        ],
        "complete_subset_adjusted": [list(map(float, v)) for v in values],
        "rate_ratios": [
            digits(
                row("Incidence rate ratio (first operation v pre‐surgery) (95% CI)")[1]
            ),
            digits(row("Incidence rate ratio (second v first operation) (95% CI)")[2]),
        ],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--download", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    if a.download:
        a.cache.mkdir(parents=True, exist_ok=True)
        for k, u in FILES.items():
            subprocess.run(
                [
                    "curl",
                    "-fLsS",
                    "--retry",
                    "2",
                    "--max-time",
                    "60",
                    u,
                    "-o",
                    str(a.cache / k),
                ],
                check=True,
            )
    archive("cohort.json", data(a.cache), a.write)
