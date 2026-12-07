"""Extract the direct randomized Scottish comparison from the two-page Table II."""

import argparse
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
URL = "https://www.jbjs.org/reader.php?name=JBJA088020249.pdf&rsuite_id=916878&type=pdf"
SHA = "8b5a619a69e36a12ed6e17a4cd9b362f308f97641dd67b91d6d653104c702860"


def record(name, data, write):
    path = ROOT / name
    if write:
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    elif json.loads(path.read_text()) != data:
        raise ValueError(f"Replay differs at {name}")


def extract(pdf):
    if hashlib.sha256(pdf).hexdigest() != SHA:
        raise ValueError("Scottish source differs from the published PDF used here")
    xml = subprocess.check_output(
        ["pdftotext", "-f", "5", "-l", "5", "-bbox", "-", "-"], input=pdf
    )
    words = ET.fromstring(xml).findall(".//{*}word")

    def cell(x0, x1, y):
        values = [
            w.text
            for w in words
            if x0 < float(w.attrib["xMin"]) < x1
            and abs(float(w.attrib["yMin"]) - y) < 1
        ]
        if len(values) != 1:
            raise ValueError("Ambiguous table cell")
        return int(values[0].rstrip(")"))

    n = [cell(384, 390, 546), cell(454, 461, 546)]
    return {
        "arms": ["hemi", "total"],
        "n": n,
        "pdf_sha256": SHA,
        "counts": {
            name: [cell(355, 370, y), cell(426, 440, y)]
            for name, y in [("procedure", 700), ("dislocation", 574), ("death", 742)]
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    if a.pdf:
        pdf = a.pdf.read_bytes()
    else:
        with urlopen(URL, timeout=45) as res:
            pdf = res.read()
    record("scottish.json", extract(pdf), a.write)
