"""Recover later outcomes from the HEALTH report, registry, and Swedish trial tables."""

import argparse
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

from source import record

S3 = "https://pmc-oa-opendata.s3.amazonaws.com/"
SOURCES = {
    "health.pdf": (
        "https://eprints.whiterose.ac.uk/id/eprint/167895/1/nejmoa1906190.pdf",
        "cdd09aa673556d91238dc191bd6cb9b084daa67a6e684f24aba1d094e2c3aa75",
    ),
    "health-reg": ("https://clinicaltrials.gov/api/v2/studies/NCT00556842", None),
    "hope-early": (
        S3 + "PMC6613852.1/PMC6613852.1.xml",
        "f2d0e94a79b30d6d612e8c1233ad2fc23144f2e470ea3125f8c9b23059101664",
    ),
    "hope-late": (
        S3 + "PMC13004233.1/PMC13004233.1.xml",
        "0c8762e0b659d0b50a39ae49c7708be7fcde09b99dbefbb28a63dbcf6329d08c",
    ),
    "B133": (
        "https://cdn-links.lww.com/permalink/jbjsoa/b/jbjsoa_2026_02_04_schmidtsdc_25-00302_sdc1.pdf",
        "fe31ea2fb9950ebf9b9770decdfa353ea445a1b776397a6a84e586653049cb04",
    ),
    "fittest": (
        S3 + "PMC9422900.1/PMC9422900.1.xml",
        "e680588a419a34e499298642b3056b1465c8fd00007fe446b63dcae8e8bd668f",
    ),
}


def read(folder, name):
    url, sha = SOURCES[name]
    if folder:
        data = (folder / name).read_bytes()
    else:
        with urlopen(url, timeout=45) as res:
            data = res.read()
    if sha and hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Source differs at {name}")
    return data


def rows(root, table):
    return [
        [" ".join("".join(c.itertext()).split()) for c in tr]
        for tr in root.findall(f".//table-wrap[@id='{table}']//tr")
    ]


def pdftext(data):
    return subprocess.check_output(
        ["pdftotext", "-layout", "-", "-"], input=data
    ).decode()


def health(pdf, registry, fittest):
    # Paper and registry print THA first. Standardize outputs to HA, THA.
    labels = {
        "procedure": "Primary end point: unplanned secondary",
        "closed": "Closed reduction of hip dislocation",
        "open": "Open reduction of hip dislocation",
        "full_exchange": "Full implant exchange",
        "partial_exchange": "Partial implant exchange",
        "dislocation": "Hip instability or dislocation**",
        "death": "Death",
        "serious": "Serious adverse event¶",
    }
    table = pdftext(pdf).split("Table 2. Trial End Points.")[-1]
    outcomes = {}
    for name, label in labels.items():
        m = re.search(
            r"^\s*" + re.escape(label) + r"\s+(\d+) \([\d.]+\)\s+(\d+) \([\d.]+\)",
            table,
            re.MULTILINE,
        )
        if not m:
            raise ValueError(f"Missing HEALTH row {label}")
        outcomes[name] = list(map(int, reversed(m.groups())))
    if (
        "One patient in the total hip arthroplasty group and three patients in the hemiarthroplasty group"
        not in table
    ):
        raise ValueError("Instability treatment linkage differs")
    reg = json.loads(registry)["resultsSection"]
    primary, *_, adverse = reg["outcomeMeasuresModule"]["outcomeMeasures"]

    def counts(items):
        groups = {i["groupId"]: int(i["value"]) for i in items}
        return [groups["OG001"], groups["OG000"]]

    if primary["groups"][1]["title"].lower() != "hemi-arthroplasty":
        raise ValueError("Unexpected registry arm order")
    n = counts(primary["denoms"][0]["counts"])
    assert (
        counts(primary["classes"][0]["categories"][0]["measurements"])
        == outcomes["procedure"]
    )
    for label, key in [("Death", "death"), ("Serious adverse event", "serious")]:
        row = next(v for v in adverse["classes"] if v["title"] == label)
        assert counts(row["categories"][0]["measurements"]) == outcomes[key]
    sub = rows(ET.fromstring(fittest), "T3")
    subgroup = {}
    for key, label in [
        ("procedure", "Unplanned secondary procedure, n (%)"),
        ("dislocation", "Hip instability or dislocation"),
        ("death", "Mortality"),
    ]:
        row = next(r for r in sub if r[0] == label)
        ft, fh, ot, oh = [int(v.split()[0]) for v in row[1:]]
        assert [fh + oh, ft + ot] == outcomes[key]
        subgroup[key] = {"fit": [fh, ft], "others": [oh, ot]}
    assert ["THA (n = 73)", "HA (n = 70)", "THA (n = 645)", "HA (n = 653)"] in sub
    return {
        "n": n,
        "events": outcomes,
        "instability_untreated_operatively": [3, 1],
        "fittest_n": [70, 73],
        "other_n": [653, 645],
        "subgroup": subgroup,
    }


def hope(early, late, supplement):
    early = ET.fromstring(early)
    late = ET.fromstring(late)
    adl = rows(early, "T2")
    i = next(i for i, r in enumerate(adl) if r[0] == "Activities of daily living")

    def fraction(v):
        return list(map(int, re.search(r"\((\d+)/(\d+)\)", v).groups()))

    early_adl = [[fraction(v) for v in r[1:3]] for r in adl[i + 1 : i + 5]]
    supp = (
        pdftext(supplement)
        .split("Activities of daily living", 1)[1]
        .split("* Continuous outcomes", 1)[0]
    )
    pairs = [
        re.findall(r"\(\d+/\d+\)", line)
        for line in supp.splitlines()
        if re.search(r"\(\d+/\d+\)", line)
    ]
    if len(pairs) != 3 or any(len(r) != 4 for r in pairs):
        raise ValueError("Unexpected long-term ADL table")
    base, four, ten = [[fraction(v) for v in r[:2]] for r in pairs]

    def body(root):
        return " ".join(" ".join(root.find("body").itertext()).split())

    early_body, late_body = body(early), body(late)
    if "Eight patients, 4 in each group, died" not in early_body:
        raise ValueError("Two-year death totals differ")
    deaths = [[4, 4]]
    for yr in (4, 10):
        m = re.search(
            rf"(?:at |At ){yr} years.*?(\d+) \(\d+%\) in the HA group and (\d+) \(\d+%\) in the THA group",
            late_body,
        )
        deaths.append(list(map(int, m.groups())))
    adverse = {r[0]: r[1:] for r in rows(early, "T3") if len(r) == 3}
    closed = list(map(int, adverse["Closed reduction"]))
    major = list(map(int, adverse["Total number of major reoperations"]))
    assert (
        adverse["Total number of hip complications"]
        == adverse["Number of patients with any hip complication"]
    )
    assert "Two of the 3 patients in the hemiarthroplasty group" in early_body
    return {
        "n": [60, 60],
        "arms": ["hemi", "total"],
        "events": {
            "procedure": [a + b for a, b in zip(closed, major, strict=True)],
            "dislocation": list(map(int, adverse["Dislocation"])),
            "death": deaths[0],
        },
        "baseline_early": early_adl[0],
        "baseline_late": base,
        "early_followup": early_adl[1:3],
        "independent_over_assessed": dict(
            zip(["2", "4", "10"], [early_adl[3], four, ten], strict=True)
        ),
        "deaths": dict(zip(["2", "4", "10"], deaths, strict=True)),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    d = {name: read(a.folder, name) for name in SOURCES}
    result = {
        "health": health(d["health.pdf"], d["health-reg"], d["fittest"]),
        "hope": hope(d["hope-early"], d["hope-late"], d["B133"]),
    }
    record("trial_counts.json", result, a.write)
