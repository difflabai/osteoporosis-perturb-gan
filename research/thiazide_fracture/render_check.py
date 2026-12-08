"""Compare a second independently encoded journal PDF with the original vector extraction."""

import argparse
import csv
import hashlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from curves import ARMS, ROOT, at, csv_string, trace
from evaluate import area

URL = "https://infekt.ch/wp-content/uploads/2017/02/jc_februar17_lechmann.pdf"
SHA = "4cdd8eed1e10769622c21a347113719e5e7ab508b1a5b4523636800da5bb78cc"


def extract(payload):
    assert hashlib.sha256(payload).hexdigest() == SHA
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "paper.pdf"
        src.write_bytes(payload)
        svg = src.with_suffix(".svg")
        subprocess.run(
            ["pdftocairo", "-f", "4", "-l", "4", "-svg", str(src), str(svg)],
            check=True,
            capture_output=True,
        )
        root = ET.parse(svg)
    curves = {}
    for node in root.iter("{http://www.w3.org/2000/svg}path"):
        d = node.get("d", "")
        if node.get("stroke-width") != "0.8" or len(d) < 3000:
            continue
        transform = np.fromstring(
            node.get("transform")
            .removeprefix("matrix(")
            .removesuffix(")")
            .replace(",", " "),
            sep=" ",
        )
        assert np.array_equal(transform[:4], [1, 0, 0, -1])
        shift = np.array([transform[4], 792 - transform[5]])
        normalized = []
        for command, raw in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
            xy = np.fromstring(raw, sep=" ").reshape(-1, 2)
            world = (xy + shift) * 10
            normalized.append(
                command + " " + " ".join(format(v, ".12f") for v in world.ravel())
            )
        first = np.fromstring(normalized[0][1:], sep=" ")
        if first[1] < 5500:
            continue
        cohort = "randomized" if first[0] < 2000 else "extended"
        key = cohort, ARMS[int(node.get("stroke-dasharray") is not None)]
        assert key not in curves
        curves[key] = trace(" ".join(normalized), cohort)
    assert len(curves) == 4
    return curves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.pdf:
        data = args.pdf.read_bytes()
    else:
        with urlopen(URL, timeout=45) as response:
            data = response.read()
    alternate = extract(data)
    output = []
    with (ROOT / "curve_outcomes.csv").open() as f:
        for row in csv.DictReader(f):
            co, h = row["cohort"], float(row["year"])
            a, c = (alternate[co, k] for k in ARMS)
            gap = float((at(c, h) - at(a, h)) * 1000)
            days = (area(c, h) - area(a, h)) * 365.25
            output.append(
                {
                    "cohort": co,
                    "year": h,
                    "alternate_gap_per_1000": gap,
                    "alternate_rmst_gain_days": days,
                    "gap_delta_per_1000": gap - float(row["prevented_per_1000"]),
                    "rmst_delta_days": days - float(row["rmst_gain_days"]),
                }
            )
    result = csv_string(output)
    dest = ROOT / "render_check.csv"
    if args.write:
        dest.write_text(result)
    else:
        assert dest.read_text() == result
    print(
        "Largest alternate-rendering deviation in quarterly gap and restricted time:",
        max(abs(r["gap_delta_per_1000"]) for r in output),
        max(abs(r["rmst_delta_days"]) for r in output),
    )


if __name__ == "__main__":
    main()
