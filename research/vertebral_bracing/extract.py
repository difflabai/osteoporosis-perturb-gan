"""Extract eligible baseline T2 counts and brace margins from the published JATS."""

import argparse
import csv
import hashlib
import io
import re
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
KEY = "PMC7294748.1"
URL = f"https://pmc-oa-opendata.s3.amazonaws.com/{KEY}/{KEY}.xml"
SHA = "14b0a5671d4105433f70c421706498c669418047d265e15a8b6f2da6bbad9564"


def extract(raw):
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Unexpected version of the cohort article")
    article = ET.fromstring(raw)
    rows = article.findall(".//table-wrap[@id='T3']//tr")
    found = []
    in_t2 = False
    for tr in rows:
        cells = [" ".join("".join(col.itertext()).split()) for col in tr]
        if cells[0] == "T2":
            in_t2 = True
        elif in_t2:
            found.append([cells[0], int(cells[1].split()[0]), int(cells[2].split()[0])])
    if [x[0] for x in found] != [
        "Confined low",
        "Diffuse high",
        "Diffuse low",
        "Fluid",
    ]:
        raise ValueError("T2 classification changed")
    brace_row = article.findall(".//table-wrap[@id='T1']//tr")[-1]
    # The two brace counts share one cell for each outcome.
    margins = [
        re.findall(r"(?:Rigid|Soft)\s+(\d+)", "".join(c.itertext())) for c in brace_row
    ]
    assert margins[1:3] == [["69", "68"], ["15", "14"]]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["baseline_t2", "union", "nonunion"])
    w.writerows(found)
    return buf.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--xml", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if args.xml:
        content = args.xml.read_bytes()
    else:
        with urlopen(URL, timeout=30) as r:
            content = r.read()
    dest = ROOT / "cohort.csv"
    result = extract(content)
    if args.write:
        dest.write_text(result)
    else:
        assert dest.read_text() == result
    print("Verified the 48-week MRI groups and the brace-by-healing margins.")
