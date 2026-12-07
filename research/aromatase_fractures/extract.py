"""Recover the randomized-arm curves and reported counts from ABCSG-18."""

import argparse
import hashlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path

import numpy as np

from data import ARMS, ROOT, STRATA, record

MANUSCRIPT_SHA = "f455ca0c29986ae48bd3e7d90c50a22a1454a9c5cc69031673dd4ed297e98b6e"
SUPPLEMENT_SHA = "a07c944608cd0a6573a1ff308affa97cf75c29e86d0dec83aa0051c0d65515d7"


def page_text(pdf, page):
    return subprocess.check_output(
        ["pdftotext", "-f", str(page), "-l", str(page), "-layout", str(pdf), "-"],
        text=True,
    )


def coordinates(path):
    raw = path.get("d").split()
    if len(raw) % 3 or any(v not in ("M", "L") for v in raw[::3]):
        raise ValueError("Unexpected curve encoding")
    return np.array(
        list(zip(map(float, raw[1::3]), map(float, raw[2::3]), strict=True))
    )


def extract_panel(paths):
    black = "rgb(0%, 0%, 0%)"
    colors = ("rgb(0%, 0%, 100%)", "rgb(100%, 0%, 0%)")
    xticks, yticks = [], []
    lines = {color: [] for color in colors}
    for path in paths:
        color = path.get("stroke")
        if color not in (black, *colors) or path.get("fill") != "none":
            continue
        pts = coordinates(path)
        # Short perpendicular tick marks span about 3.6 points. Legends sit
        # much further up the graph and have no relationship with either axis.
        dx, dy = pts[-1] - pts[0]
        if color == black and len(pts) == 2:
            if abs(dx) < 0.01 and 3 < dy < 4:
                xticks.append(pts[-1, 0])
            if abs(dy) < 0.01 and 3 < dx < 4:
                yticks.append(pts[-1, 1])
        elif color in colors and len(pts) > 20:
            lines[color].append(pts)
    xticks.sort()
    yticks.sort()
    if len(xticks) != 13 or len(yticks) != 7:
        raise ValueError("Expected six-month and five-percentage-point tick marks")
    result = {}
    for arm, color in zip(ARMS, colors, strict=True):
        (line,) = lines[color]
        if (
            np.any(np.diff(line, axis=0) < -0.01)
            or not np.allclose(line[0], (xticks[0], yticks[0]), atol=0.02)
            or line[-1, 0] < xticks[6]
        ):
            raise ValueError("Incomplete or nonmonotone survival curve")
        yy = [line[line[:, 0] <= x + 0.0001, 1][-1] for x in xticks[:7]]
        result[arm] = np.interp(yy, yticks, np.arange(7) * 0.05).round(5).tolist()
    return result


def extract(main, supplement, write):
    for path, digest in [(main, MANUSCRIPT_SHA), (supplement, SUPPLEMENT_SHA)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected PDF bytes in {path}")
    body = page_text(main, 7)
    appendix = page_text(supplement, 62)
    risk_rows = re.findall(
        r"^\s*(Placebo|Denosumab)\s+((?:\d+\s+){12}\d+)\s*$", appendix, re.MULTILINE
    )
    if len(risk_rows) != 4:
        raise ValueError("Expected two risk tables")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "figure.svg"
        subprocess.run(
            ["pdftocairo", "-f", "62", "-l", "62", "-svg", str(supplement), str(page)],
            check=True,
        )
        groups = {}
        for path in ET.parse(page).getroot().iter("{http://www.w3.org/2000/svg}path"):
            if path.get("transform") and path.get("stroke"):
                groups.setdefault(path.get("transform"), []).append(path)
    if len(groups) != 2:
        raise ValueError("Expected two Figure S2 panels")
    for i, (stratum, paths) in enumerate(zip(STRATA, groups.values(), strict=True)):
        estimates = extract_panel(paths)
        symbol = "≥" if stratum == "normal" else "<"
        row = re.search(
            r"T-score " + symbol + r"[–−]1\s+(\d+)/(\d+)\s+(\d+)/(\d+)", body
        )
        drug, ndrug, control, ncontrol = map(int, row.groups())
        source = {"stratum": stratum, "months": list(range(0, 37, 6)), "arms": {}}
        for j, (arm, n, events) in enumerate(
            zip(ARMS, [ncontrol, ndrug], [control, drug], strict=True)
        ):
            name, series = risk_rows[2 * i + j]
            at_risk = list(map(int, series.split()))[:7]
            if (
                name.lower() != arm
                or at_risk[0] != n
                or any(x < y for x, y in pairwise(at_risk))
            ):
                raise ValueError("Invalid figure risk table")
            if not re.search(rf"{name}\s+{events}\s*/\s*{n}\b", appendix):
                raise ValueError("Event count differs between main and supplement")
            source["arms"][arm] = {
                "at_risk": at_risk,
                "first_fractures_at_lock": events,
                "km_risk": estimates[arm],
            }
        record(ROOT / "sources" / f"{stratum}.json", source, write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main", type=Path)
    parser.add_argument("supplement", type=Path)
    parser.add_argument("--write", action="store_true")
    a = parser.parse_args()
    extract(a.main, a.supplement, a.write)
