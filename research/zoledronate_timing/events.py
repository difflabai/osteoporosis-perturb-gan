"""Recover the month, status and recorded trigger of each Fig. 2 infusion."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

import cv2
import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import find_objects, label

HERE = Path(__file__).resolve().parent
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC13710579.1/PMC13710579.1.pdf"
SHA = "a4fd9409836c33e0062f671215549000e20b99598e90386130494bad054d877b"
TRIGGERS = ("ctx", "density", "both")


def table(frame, name, write):
    text = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    dest = HERE / name
    if write:
        dest.write_text(text)
    elif dest.read_text() != text:
        raise ValueError(f"Replay differs for {name}")


def read(path, split, write):
    if not path.exists():
        with urlopen(URL, timeout=30) as r:
            payload = r.read()
        assert hashlib.sha256(payload).hexdigest() == SHA
        path.write_bytes(payload)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "plot"
        subprocess.run(
            ["pdfimages", "-f", "6", "-l", "6", "-j", str(path), str(prefix)],
            check=True,
        )
        a = np.asarray(Image.open(str(prefix) + "-000.jpg").convert("L"))
    assert a.shape == (1172, 2035)
    ticks = [
        (s[0].start + s[0].stop - 1) / 2
        for s in find_objects(label(a[:1095, 161] < 100)[0])
    ]
    assert len(ticks) == 6 and np.ptp(np.diff(ticks)) <= 2
    mask = (a < 120).astype(np.uint8)
    mask[:, : 300 if split == "source" else 1100] = 0
    mask[:, 1100 if split == "source" else 1950 :] = 0
    mask[:38] = 0
    mask[1090:] = 0
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    rows = []
    for v in contours:
        x, y, w, h = cv2.boundingRect(v)
        if w < 5 or h < 5:
            continue
        assert 15 <= w <= 25 and 15 <= h <= 23, (x, y, w, h)
        hull = cv2.convexHull(v)
        area = cv2.contourArea(hull)
        ratio = area / ((w - 1) * (h - 1))
        filled = bool(mask[y + h // 2, x + w // 2])
        if ratio < 0.66:
            reason = "both"
        elif ratio > 0.91:
            reason = "density"
        elif filled and cv2.contourArea(v) / area < 0.85:
            reason = "scheduled"
        else:
            reason = "ctx"
        cx, cy = x + (w - 1) / 2, y + (h - 1) / 2
        arm = ["6M", "9M", "OBS", "OBS-BP"][np.searchsorted([705, 1100, 1500], cx)]
        month = (ticks[-1] - cy) * 30 / (ticks[-1] - ticks[0])
        rows.append(
            (
                arm,
                round(cx, 2),
                round(cy, 2),
                month,
                "first" if filled else "repeat",
                reason,
            )
        )
    out = pd.DataFrame(
        rows, columns=["arm", "x", "y", "month_from_baseline", "status", "trigger"]
    ).sort_values(["arm", "month_from_baseline", "x"])
    table(out, split + "_events.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("split", choices=["source", "target"])
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    read(a.pdf, a.split, a.write)
