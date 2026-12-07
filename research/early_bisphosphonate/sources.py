"""Recover randomized outcomes, cortical categories and external measurements."""

import argparse
import hashlib
import re
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET

import requests
from bs4 import BeautifulSoup
from study import load, record

BRISTOL = "https://research-information.bris.ac.uk/ws/files/"
FILES = {
    "fabw.pdf": (
        BRISTOL + "182513750/FaB_Paper_JBMR_Version_Rev_2_080119.pdf",
        "9a051ebbf0707098f0049cc70e3f6a5023eadf77154f0f5527a722112fc5c9ad",
    ),
    "supp.pdf": (
        BRISTOL + "206847835/Full_text_PDF_Supplementary_Material.pdf",
        "cbc7b71e035d414c13e55e0daaacf8f0503300e55158f533c53c26d7aed994c6",
    ),
    "PMC5114257.xml": (
        "https://pmc-oa-opendata.s3.amazonaws.com/PMC5114257.1/PMC5114257.1.xml",
        "0bfcbbe8fd24d0030244ed92f291554338f7c2db72d8d59a076c14aae4eb806c",
    ),
    "ct": (
        "https://www.clinicaltrialsregister.eu/ctr-search/trial/2011-000988-28/results",
        None,
    ),
}


def read(name, cached):
    url, digest = FILES[name]
    if cached:
        data = (cached / name).read_bytes()
    else:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.content
    if name.endswith(".pdf"):
        rendered = subprocess.run(
            ["pdftotext", "-layout", "-", "-"],
            input=data,
            capture_output=True,
            check=True,
        )
        # The university adds a date-stamped coversheet to each download.
        body = "\f".join(rendered.stdout.decode().split("\f")[1:])
        if hashlib.sha256(" ".join(body.split()).encode()).hexdigest() != digest:
            raise ValueError(f"Text or edition changed: {name}")
        return body
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Source changed: {name}")
    return data


def extract(cached):
    main = " ".join(read("fabw.pdf", cached).split())
    supplemental = read("supp.pdf", cached)
    section = main.split(
        "The proportion of patients with a united fracture at each time-point", 1
    )[1].split("A time-to event analysis", 1)[0]
    counts = [
        (int(x), int(y)) for x, y in re.findall(r"(\d+)/(\d+) \([\d.]+%\)", section)
    ]
    if len(counts) != 8:
        raise ValueError("Expected four paired visits")
    s1 = supplemental.split("Supplementary Table 1.", 1)[1].split(
        "Values are numbers", 1
    )[0]
    blocks = re.split(r"\s+Week [2468]\s+", s1)[1:]
    visits = {}
    for week, block in zip([2, 4, 6, 8], blocks, strict=True):
        j = [4, 2, 6, 8].index(week) * 2
        categories = re.findall(
            r"(?:^|\s)([0-4])\s+(\d+) \([\d.]+%\)\s+(\d+) \([\d.]+%\)", block
        )
        if [int(v[0]) for v in categories] != list(range(5)):
            raise ValueError("Cortical rows differ")
        visits[str(week)] = {}
        for idx, k in enumerate(["alendronate", "placebo"]):
            n, assessed = counts[j + idx]
            visits[str(week)][k] = {
                "week": week,
                "assessed": assessed,
                "union": n,
                "cortices": [int(c[idx + 1]) for c in categories],
            }
    for v in load("placebo.json")["visits"]:
        if visits[str(v["week"])]["placebo"] != v:
            raise ValueError("Trial differs from frozen placebo data")
    final = supplemental.split("Supplementary table 2.", 1)[1].split("Week 26", 1)[1]
    functional = {}
    for outcome in ["DASH score", "Pain score", "Grip strength deficit"]:
        line = next(line for line in final.splitlines() if outcome in line)
        functional[outcome] = [
            [float(x), float(y)]
            for x, y in re.findall(r"([\d.]+)\s*±\s*([\d.]+)", line)
        ]
    mal = re.search(r"Malunion\s+(\d+) \([\d.]+%\)\s+(\d+) \([\d.]+%\)", main)
    if (
        not mal
        or "available for 197 subjects in the alendronic acid arm and 182 subjects in the placebo arm"
        not in main
    ):
        raise ValueError("Malunion source differs")
    registry = BeautifulSoup(read("ct", cached), "html.parser")
    rows = {}
    for tr in registry.select("tr"):
        cells = [
            t.get_text(" ", strip=True)
            for t in tr.find_all(["td", "th"], recursive=False)
        ]
        if cells and cells[0] in [
            "Fracture healed = yes",
            "Fracture healed = no",
            "Fracture healed = missing",
        ]:
            rows[cells[0]] = list(map(int, cells[1:]))
    if [rows["Fracture healed = " + s][2] for s in ["yes", "no", "missing"]] != [
        100,
        289,
        32,
    ]:
        raise ValueError("Registry ITT totals differ")
    ext = " ".join(
        " ".join(ET.fromstring(read("PMC5114257.xml", cached)).itertext()).split()
    )
    a = re.search(
        r"at six weeks in (\d+) patients.*?at ten weeks in (\d+) patients", ext
    )
    b = re.search(
        r"In group B, radiographic fracture union was achieved at 6 weeks in (\d+) patients.*?at 10 weeks in (\d+) patients",
        ext,
    )
    if not a or not b:
        raise ValueError("External series changed")
    return {
        "randomized": {"alendronate": 215, "placebo": 206},
        "visits": visits,
        "registry_primary_cells": rows,
        "week26_means_sd": functional,
        "malunion": {"alendronate": [int(mal[1]), 197], "placebo": [int(mal[2]), 182]},
        "shoulder_first_bridge_6_and_10_weeks": {
            "early": list(map(int, a.groups())),
            "delayed": list(map(int, b.groups())),
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dir", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    record("outcomes.json", extract(a.dir), a.write)
