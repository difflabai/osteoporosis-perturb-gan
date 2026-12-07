"""Verify the northern incidence table and the English outcome definitions."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import re
import tempfile
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
SOURCES = {
    name + ".xml": f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml"
    for name, pmc in {
        "north": "PMC7449240",
        "england": "PMC13110635",
        "validation": "PMC4112756",
        "strategy": "PMC7713036",
        "hip": "PMC8436954",
    }.items()
}
SOURCES["codelists.zip"] = (
    "https://zenodo.org/api/records/18770533/files/nkumar4925/bisphosphonate_cprd-v1.0.1.zip/content"
)


def table(doc, table_id):
    t = doc.find(f".//table-wrap[@id='{table_id}']")
    return [
        [" ".join("".join(cell.itertext()).split()) for cell in row]
        for row in t.iter("tr")
    ]


def northern(doc):
    rows = list(doc.find(".//table-wrap").iter("tr"))[1:]
    counts = []
    time = []
    rates = []
    women = []
    for row in rows:
        _, persons, _, years, estimate = ["".join(c.itertext()).strip() for c in row]
        y = int(years.replace(",", ""))
        p = int(estimate.split()[0])
        candidates = [
            k
            for k in range(1 + int((p + 1) * y / 100_000) + 1)
            if p - 0.5 <= 100_000 * k / y < p + 0.5
        ]
        counts.append(candidates)
        time.append(y)
        rates.append(p)
        women.append(int(persons.replace(",", "")))
    total = 107
    assert str(total) in " ".join(doc.find(".//abstract").itertext())
    options = [list(k) for k in itertools.product(*counts) if sum(k) == total]
    if len(options) != 1:
        raise ValueError(f"Northern primary counts not uniquely recovered: {options}")
    return {
        "people_entering_band": women,
        "person_years": time,
        "published_crude": rates,
        "compatible_event_counts": options,
    }


def codes(archive):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != "3d5e82a74258ddf2fd9e4e5462b0522abcc0aa141757db84e294eb96a20c9049":
        raise ValueError("English outcome-definition release differs")
    result = {}
    with ZipFile(archive) as z:
        for system, col, label in [
            ("icd10_codes", "icd10_code", "hospital"),
            ("cprd_medcodes", "medcode_id", "primary_care"),
        ]:
            (name,) = [
                n
                for n in z.namelist()
                if n.endswith(f"atypical_fractures_{system}.csv")
            ]
            rows = list(csv.DictReader(io.StringIO(z.read(name).decode("utf-8-sig"))))
            humerus = [
                r[col]
                for r in rows
                if re.search(r"humer", r["description"], re.IGNORECASE)
            ]
            result[label] = {
                "rows": len(rows),
                "distinct_codes": len({r[col] for r in rows}),
                "humerus_codes": humerus,
            }
    return result


def collect(cache):
    for name, url in SOURCES.items():
        if not (cache / name).exists():
            with urlopen(url, timeout=35) as response:
                (cache / name).write_bytes(response.read())
    north = northern(ET.parse(cache / "north.xml"))
    english = ET.parse(cache / "england.xml")
    row = table(english, "T3")[2]
    assert row[0] == "Overall incidence over 0-2 years"
    eng = {
        "counts": [int(row[1]), int(row[4])],
        "person_years": [int(row[2].replace(" ", "")), int(row[5].replace(" ", ""))],
        "definitions": codes(cache / "codelists.zip"),
    }
    row = next(
        r for r in table(english, "T2") if r[0].startswith("Prescription interruption")
    )
    eng["fragility_odds_ratio_after_3_and_5_years"] = [row[4], row[8]]
    validation = ET.parse(cache / "validation.xml")
    val = next(
        r
        for r in table(validation, "T4")
        if len(r) > 1 and r[0].startswith("· Any position")
    )
    assert val[1:3] == ["187 (100)", "6 (3-10)"]
    strategy = " ".join(
        " ".join(ET.parse(cache / "strategy.xml").getroot().itertext()).split()
    )
    assert "93 per 100,000" in strategy and "336 per 100,000" in strategy
    hip = table(ET.parse(cache / "hip.xml"), "zoi200825t2")[-1]
    assert (
        hip[0] == "5" and hip[1] == "23.0 (13.1-32.9)" and hip[-2] == "26.8 (21.6-32.1)"
    )
    return {
        "north": north,
        "england": eng,
        "US_ICD9_validation": {
            "identified": 187,
            "radiographic_ppv_percent": [6, 3, 10],
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        cache = args.cache or Path(tmp)
        cache.mkdir(parents=True, exist_ok=True)
        txt = json.dumps(collect(cache), indent=2, ensure_ascii=False) + "\n"
    file = ROOT / "observations.json"
    if args.write:
        file.write_text(txt)
    elif file.read_text() != txt:
        raise ValueError("Published source values changed")
    print(
        "Verified northern event counts, person-time, English study definitions and safety sources"
    )
