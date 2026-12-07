"""Read the Colorado, Korean and UK tables from the original published files."""

import argparse
import csv
import hashlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

from forecast import ROOT, save

PAPERS = {
    "stop": (
        "PMC10092421",
        "851e6afe18ae483217ce1169254a09ed32cb155fd7fbb7bd8f164fa4c3b23b04",
    ),
    "colorado": (
        "PMC8842832",
        "45f3065319c38d2700f72c2e01207f7db8dd663428e39df8cf64cdb021218b8f",
    ),
    "korea": (
        "PMC11695474",
        "d1c72f2f245b095a02bb8f855f3b5c5f3438823f987b7dfc1da5e62d73411b63",
    ),
}
UK = "https://livrepository.liverpool.ac.uk/3095578/1/authors%20copy.pdf"


def fetch(url, sha, path):
    if not path.exists():
        with urlopen(url, timeout=45) as response:
            path.write_bytes(response.read())
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Source hash changed at {url}")
    return data


def article(name, cache):
    pmc, sha = PAPERS[name]
    url = f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml"
    return ET.fromstring(fetch(url, sha, cache / (pmc + ".xml")))


def words(node):
    return " ".join("".join(node.itertext()).split())


def table(root, number):
    target = next(
        t
        for t in root.findall(".//table-wrap")
        if t.findtext("label").strip(".") == f"Table {number}"
    )
    return [[words(cell) for cell in row] for row in target.findall(".//tr")]


def colorado(root):
    t = table(root, 2)

    def pair(prefix):
        row = next(row for row in t if row[0].startswith(prefix))
        return [int(x.split()[0]) for x in row[1:3]]

    counts = pair("Number of denosumab dosing intervals")
    late = pair("Number with delayed dosing")
    with (ROOT / "source.csv").open() as stream:
        training = list(csv.DictReader(stream))
    assert counts == [int(r["intervals"]) for r in training]
    assert late == [int(r["late"]) for r in training]
    cases = table(root, 3)[1:]
    display = {}
    for stage in ("PRE", "MID", "POST"):
        rows = [row for row in cases if row[1] == stage]
        display[stage] = {
            "patients": len(rows),
            "listed_fractures": sum(int(row[2]) for row in rows),
            "flagged_delay": sum(row[4] == "Y" for row in rows),
        }
    return {
        "intervals": counts,
        "late": late,
        "patients": pair("Number of patients who received"),
        "ever_late": pair("# Patients"),
        "years": pair("Total number years"),
        "fractures": pair("Number of confirmed fractures while"),
        "after_late": pair("Number with a confirmed fracture after"),
        "case_listing": display,
    }


def korea(root):
    rows = table(root, 2)
    assert rows[1][1].startswith("181–210") and rows[2][0] == "Cases"
    ints = lambda r: [int(x.replace(",", "")) for x in r[1:]]
    out = {"days": rows[1], "intervals": ints(rows[2])}
    for name, start in (("all", 3), ("vertebral", 9)):
        assert (
            rows[start + 1][0:1] == ["Fracture"] and rows[start + 2][0] == "Case-year"
        )
        events = ints(rows[start + 1])
        years = ints(rows[start + 2])
        reported = [float(s.split()[0]) for s in rows[start + 3][1:]]
        rates = [100 * e / y for e, y in zip(events, years, strict=True)]
        assert max(abs(a - b) for a, b in zip(reported, rates, strict=True)) < 0.006
        out[name] = {
            "fractures": events,
            "case_years": years,
            "rates_per_100_years": rates,
            "rate_differences_per_100_years": [x - rates[1] for x in rates],
            "reported_hazard_ratios": rows[start + 4][1:],
        }
    return out


def stopping(root):
    rows = table(root, 3)
    assert "N = 327" in rows[0][1] and "N = 475" in rows[0][2]
    return {
        "denominators_placebo_denosumab": [327, 475],
        "fractured_after_stopping": {
            row[0]: [int(row[1].split()[0]), int(row[3].split()[0])] for row in rows[2:]
        },
    }


def uk(cache):
    path = cache / "uk.pdf"
    fetch(UK, "9c6436d9e22e3a681d396e4c8096dfaf215ef9bdcfcda6649afe4c4c7af697c1", path)
    page = subprocess.check_output(
        ["pdftotext", "-f", "25", "-l", "25", "-layout", str(path), "-"], text=True
    ).replace("−", "-")
    out = {}
    for section in (
        "Composite fractures",
        "Major osteoporotic fractures",
        "Vertebral fractures",
        "Hip fractures",
        "Nonvertebral fractures",
    ):
        block = page.split(section, 1)[1]
        rows = {}
        for prefix, key, n in [
            ("Risk over 6 mo", "risk", 3),
            ("Risk difference over 6 mo", "difference", 2),
            ("Fully adjusted HR", "hazard_ratio", 2),
        ]:
            line = next(
                line for line in block.splitlines() if line.strip().startswith(prefix)
            )
            matches = re.findall(r"(-?[\d.]+) \((-?[\d.]+) to (-?[\d.]+)\)", line)
            assert len(matches) == n
            rows[key] = [[float(x) for x in triple] for triple in matches]
        out[section] = rows
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        cache = a.cache or Path(tmp)
        data = {
            "colorado": colorado(article("colorado", cache)),
            "korea": korea(article("korea", cache)),
            "uk": uk(cache),
            "cessation": stopping(article("stop", cache)),
        }
        save("clinical.json", data, a.write)
    print("Verified clinical source tables")
