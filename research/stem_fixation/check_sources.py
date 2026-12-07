"""Check the original clinical tables and compare independent copies of WHiTE 5."""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup
from data import ROOT


def pdf_text(raw):
    return subprocess.run(
        ["pdftotext", "-layout", "-", "-"], input=raw, check=True, capture_output=True
    ).stdout.decode()


def normal(raw, selector):
    if selector == "pdf":
        return raw
    if selector == "centres":
        # The registry generates and timestamps a fresh PDF on download.
        parts = pdf_text(raw).split("Study participating centre")[1:]
        return "\n".join(p.strip().splitlines()[0] for p in parts).encode()
    element = BeautifulSoup(raw, "html.parser").select_one(selector)
    if element is None:
        raise ValueError(f"Missing source section {selector}")
    return " ".join(element.get_text(" ", strip=True).split()).encode()


def row_values(raw, label):
    rows = BeautifulSoup(raw, "html.parser").select_one("table").find_all("tr")
    for row in rows:
        cells = [c.get_text(" ", strip=True) for c in row.find_all(["td", "th"])]
        if cells and cells[0] == label:
            return [int(re.match(r"\d+", c)[0]) for c in cells[1:3]]
    raise ValueError(f"Missing published table row {label}")


def verify(directory):
    manifest = json.loads((ROOT / "sources/documents.json").read_text())
    originals = {}
    for name, spec in manifest.items():
        if spec.get("archived_crosscheck") and (
            directory is None or not (directory / name).exists()
        ):
            continue
        if directory:
            raw = (directory / name).read_bytes()
        else:
            req = Request(
                spec["url"], headers={"User-Agent": "stem-fixation-research/1.0"}
            )
            with urlopen(req, timeout=30) as r:
                raw = r.read()
        if hashlib.sha256(normal(raw, spec["selector"])).hexdigest() != spec["sha256"]:
            raise ValueError(f"Source changed: {name}")
        originals[name] = raw
    figures = json.loads((ROOT / "sources/clinical.json").read_text())
    figved = json.loads((ROOT / "sources/figved.json").read_text())
    parker = json.loads((ROOT / "sources/parker.json").read_text())
    table = originals["figved-table4.html"]
    if (
        row_values(table, "Postoperative periprosthetic fracture")
        != figved["fractures"]
        or row_values(table, "Intraoperative periprosthetic fracture")
        != figures["figved"]["intraoperative_fractures"]
    ):
        raise ValueError("Figved fracture rows differ")
    header = BeautifulSoup(table, "html.parser").select_one("table tr").get_text(" ")
    if [int(n) for n in re.findall(r"n\s*=\s*(\d+)", header)] != figved["denominator"]:
        raise ValueError("Figved hip denominators differ")
    abstract = normal(originals["parker.html"], ".abstract").decode()
    if "uncemented group (five vs two cases" not in abstract or parker["fractures"] != [
        2,
        5,
    ]:
        raise ValueError("Parker fracture counts differ")
    parker_pdf = pdf_text(originals["parker3.pdf"])
    if "200 to each group" not in parker_pdf or parker["denominator"] != [200, 200]:
        raise ValueError("Parker allocation differs")
    w = figures["white5"]
    for doc in ("warwick.pdf", "white5.pdf"):
        if doc not in originals:
            continue
        text = pdf_text(originals[doc])
        timeline = [
            [int(m[0]), int(m[1])]
            for m in re.findall(
                r"\((\d+) total\) Died\s+\d+ \((\d+) total\) Died", text
            )
        ]
        if timeline != [w[f"deaths_at_{month}"] for month in ("1mo", "4mo", "12mo")]:
            raise ValueError(f"Published mortality totals differ in {doc}")
        row = re.search(
            r"Periprosthetic fracture\s+(\d+) \(0\.5\)\s+(\d+) \(2\.1\)", text
        )
        if (
            not row
            or list(map(int, row.groups()))
            != w["recorded_periprosthetic_fracture_at_12mo"]
        ):
            raise ValueError(f"WHiTE 5 Table 3 differs in {doc}")
        c, u = w["assigned"]
        if not re.search(rf"\(N = {c}\)\s+\(N = {u}\)", text):
            raise ValueError(f"WHiTE 5 group sizes differ in {doc}")
        if not re.search(
            r"436\s+0\.371\s*±\s*0\.356\s+441\s+0\.315\s*±\s*0\.342\s+0\.055 \(0\.009 to 0\.101\)",
            text,
        ):
            raise ValueError(f"WHiTE 5 primary quality-of-life row differs in {doc}")
    table = BeautifulSoup(originals["talsnes-table3.html"], "html.parser").select_one(
        "table"
    )
    deaths, totals = [], []
    for row in table.find_all("tr"):
        cells = [cell.get_text(" ", strip=True) for cell in row.find_all("td")]
        if len(cells) > 3 and cells[1] in ("Cemented", "Uncemented"):
            deaths.append(int(cells[2]))
            totals.append(int(cells[3].replace(",", "")))
    expected = figures["talsnes"]["rows"]
    if deaths != [
        i for r in expected for i in r["died_day_0_or_1"][::-1]
    ] or totals != [i for r in expected for i in r["operations"][::-1]]:
        raise ValueError("Registry strata or overall count differs")
    sites = normal(originals["white-reg.pdf"], "centres").decode().splitlines()
    if len(set(sites)) != 14 or any("Peterborough" in s for s in sites):
        raise ValueError("Registry site list differs")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-dir", type=Path)
    verify(p.parse_args().source_dir)
    print(
        "Verified original publications, fixation denominators, registered sites and registry strata"
    )
