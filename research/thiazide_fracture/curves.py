"""Read the original ALLHAT Figure 2 vector paths and calibrate their published axes."""

import argparse
import csv
import hashlib
import io
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

import numpy as np

ROOT = Path(__file__).resolve().parent
URL = (
    "https://opus.lib.uts.edu.au/bitstream/10453/125448/1/01714638-201701000-00020.pdf"
)
SHA = "b42b25e4120583bd11026b65e091a8fd824d1b3beff8c58f64d14e2b4d548ea9"
# Coordinates in tenths of PDF points, before the page's (0.1,-0.1) transform.
# Zero ticks, distance between one-year ticks, and the distance between 0.00 and 0.01 risk.
AXES = {
    "randomized": (1276.76, 267.16, 5839.73, 169.09),
    "extended": (3422.42, 205.09, 5839.73, 169.09),
}
ARMS = ("chlorthalidone", "amlodipine_or_lisinopril")


def pdf(path):
    if path is None:
        with urlopen(URL, timeout=45) as response:
            data = response.read()
    else:
        data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA
    return data


def paths(data):
    with tempfile.TemporaryDirectory() as directory:
        src = Path(directory) / "paper.pdf"
        svg = src.with_suffix(".svg")
        src.write_bytes(data)
        subprocess.run(
            ["pdftocairo", "-f", "4", "-l", "4", "-svg", str(src), str(svg)],
            check=True,
            capture_output=True,
        )
        root = ET.parse(svg)
    results = {}
    for node in root.iter("{http://www.w3.org/2000/svg}path"):
        d = node.get("d", "")
        if node.get("stroke-width") != "8" or len(d) < 3000:
            continue
        first = re.match(r"M ([\d.]+) ([\d.]+)", d)
        if not first or float(first[2]) < 5500:
            continue
        cohort = "randomized" if float(first[1]) < 2000 else "extended"
        arm = ARMS[int(node.get("stroke-dasharray") is not None)]
        assert (cohort, arm) not in results
        results[cohort, arm] = d
    assert len(results) == 4
    return results


def trace(d, cohort):
    points = []
    for command, raw in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        coords = np.fromstring(raw, sep=" ").reshape(-1, 2)
        if command in ("M", "L"):
            assert len(coords) == 1
            points.append(coords[0])
        else:
            assert command == "C" and len(coords) == 3
            a = points[-1]
            b, c, e = coords
            t = np.linspace(0, 1, 25)[1:, None]
            points.extend(
                (1 - t) ** 3 * a
                + 3 * (1 - t) ** 2 * t * b
                + 3 * (1 - t) * t**2 * c
                + t**3 * e
            )
    x, y = np.array(points).T
    x0, dx, y0, dy = AXES[cohort]
    t = (x - x0) / dx
    r = (y - y0) / dy * 0.01
    assert np.max(np.maximum.accumulate(t) - t) < 0.025
    assert np.max(np.maximum.accumulate(r) - r) < 0.0005
    return np.maximum.accumulate(t), np.maximum.accumulate(np.maximum(r, 0))


def at(curve, t):
    x, y = curve
    assert np.min(t) >= 0 and np.max(t) <= x[-1] + 0.07
    v = np.interp(t, x, y)
    return np.where(np.asarray(t) == 0, 0, v)


def csv_string(rows):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return s.getvalue()


def early(data):
    lines = paths(data)
    times = np.arange(11) / 4
    rows = []
    for arm in ARMS:
        risk = at(trace(lines["randomized", arm], "randomized"), times)
        for j, inc in enumerate(np.diff(-np.log1p(-risk)), 1):
            rows.append(
                {
                    "arm": arm,
                    "quarter": j,
                    "end_year": times[j],
                    "cumulative_risk": risk[j],
                    "increment_per_1000": inc * 1000,
                }
            )
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    data = csv_string(early(pdf(args.pdf)))
    dest = ROOT / "early_quarters.csv"
    if args.write:
        dest.write_text(data)
    else:
        assert dest.read_text() == data
    print("Verified 20 early quarterly measurements from the randomized-period panel.")
