"""Recover the independently published clinic rates, delay distribution and event chart."""

import argparse
import re
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from forecast import save
from PIL import Image
from sources import fetch, table, words

PREFIX = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13447343.1/"
FILES = {
    "target.xml": (
        "PMC13447343.1.xml",
        "51d72a30161c6e506e5882d224cb7c6378735b1e30c79cffaff40c329a6400d4",
    ),
    "fig1.jpg": (
        "11657_2026_1725_Fig1_HTML.jpg",
        "d998aa6eeaa5d4936a5a5692cdb63dd5dee98a4960c23f544b130df432272d3b",
    ),
    "fig2.jpg": (
        "11657_2026_1725_Fig2_HTML.jpg",
        "8149ddcc8f970e14406b504f0b295fadb0c097659f6650a72ac7fcb3dffd784a",
    ),
}


def histogram(path):
    rgb = np.asarray(Image.open(path)).astype(int)
    heights = []
    for x in np.linspace(123, 690, 8).round().astype(int):
        patch = rgb[112:392, x - 6 : x + 7]
        # Medium blue bars, excluding the overlaid dark smooth curve.
        blue = (patch[:, :, 2] > 155) & (patch[:, :, 1] > 105) & (patch[:, :, 0] < 150)
        y = np.flatnonzero(blue.sum(axis=1) >= 7)
        heights.append(round((392 - (112 + y[0])) / (281 / 16)) if len(y) else 0)
    return heights


def chart(path):
    rgb = np.asarray(Image.open(path)).astype(float)
    blue = rgb[:, :, 2] - (rgb[:, :, 0] + rgb[:, :, 1]) / 2 > 90
    values = []
    # Twenty-six dated late doses, followed by an open run at study end.
    for x in np.linspace(69, 652, 27).round().astype(int):
        strip = blue[87:358, x - 2 : x + 3].sum(axis=1)
        strength = np.convolve(strip, np.ones(7), mode="same")
        y = 87 + np.flatnonzero(strength >= strength.max() - 1).mean()
        values.append(round((349 - y) / ((349 - 93) / 90)))
    return values


def extract(cache):
    for local, (remote, sha) in FILES.items():
        fetch(PREFIX + remote, sha, cache / local)
    root = ET.parse(cache / "target.xml")
    paragraphs = [words(p) for p in root.findall(".//body//p")]
    p = next(
        s
        for s in paragraphs
        if "After both interventions were implemented in clinic, non-adherence" in s
    )
    pre, post = map(float, re.findall(r"([\d.]+)%", p)[:2])
    sample = table(root, 2)
    counsel = [int(x) for x in sample[3][1:]]
    encounters = [int(x) for x in sample[2][1:]]
    assert "instances" in sample[3][0] and "injections" in sample[2][0]
    counts = histogram(cache / "fig1.jpg")
    runs = chart(cache / "fig2.jpg")
    assert sum(counts) == sum(counsel) == len(runs) - 1
    assert sum(encounters) == 451 and (pre, post) == (20.8, 4.9)
    return {
        "reported_percent": [pre, post],
        "counseling": {"late": counsel, "encounters": encounters},
        "histogram_axis_days": list(range(210, 512, 43)),
        "histogram_counts": counts,
        "completed_runs": runs[:-1],
        "open_tail": runs[-1],
        "baseline_calendar_2021_runs": 9,
        "visual_process_shift_after_runs": 15,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    p.add_argument("--cache", type=Path)
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        save("clinic.json", extract(args.cache or Path(tmp)), args.write)
    print("Verified repeat-dose outcomes and both primary figures")
