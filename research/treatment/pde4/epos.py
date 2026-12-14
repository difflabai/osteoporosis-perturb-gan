"""Transcribe selected 24-week descriptors from Table 2 of EPos. No control arm."""

import argparse
import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

from readings import ROOT, save

FILE = "PMC13452132.1.xml"
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13452132.1/" + FILE
SHA = "78c89adab26d8599d26783b7f85df36beabfa3c9c7532b1e6daca13bb6693ca8"


def extract(cache, fetch):
    f = cache / FILE
    if not f.exists() and fetch:
        cache.mkdir(parents=True, exist_ok=True)
        with urlopen(URL, timeout=45) as data:
            b = data.read()
        if hashlib.sha256(b).hexdigest() != SHA:
            raise ValueError("Study changed")
        f.write_bytes(b)
    if hashlib.sha256(f.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong study")
    tree = ET.parse(f)
    tables = [t for t in tree.iter("table-wrap") if t.findtext("label") == "Table 2"]
    if len(tables) != 1:
        raise ValueError("Table number")
    entries = [
        [" ".join("".join(c.itertext()).split()) for c in r]
        for r in tables[0].iter("tr")
    ]
    if not any(
        r[:3] == ["Structural entheseal lesions (N)", "4/18", "4/18"] for r in entries
    ):
        raise ValueError("Lesion counts")
    info = []
    for endpoint in [
        "Total entheseal vBMD (mg HA/cm3)",
        "Total vBMD",
        "Failure load",
        "Stiffness",
    ]:
        hits = [(i, t) for i, t in enumerate(entries) if t[0] == endpoint]
        if len(hits) != 1:
            raise ValueError(endpoint)
        i, (_, a, b, p) = hits[0]
        if not endpoint.startswith("Total entheseal") and not any(
            r[0] == "Distal Radius" for r in entries[:i]
        ):
            raise ValueError("Site")
        left, right = [float(v.split()[0]) for v in (a, b)]
        info.append(
            {
                "outcome": endpoint,
                "baseline": a,
                "week24": b,
                "p_value": float(p),
                "percent_change_of_means": 100 * (right / left - 1),
            }
        )
    return pd.DataFrame(info)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--fetch", action="store_true")
    a = p.parse_args()
    x = extract(a.cache, a.fetch)
    save(ROOT / "epos.csv", x, a.write)
    print(x.to_string(index=False))
