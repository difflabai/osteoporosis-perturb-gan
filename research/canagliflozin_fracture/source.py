"""Read CANVAS fixed-dose curves before examining external trials."""

import argparse
import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
ARMS = ("placebo", "100mg", "300mg")
HOST = "https://pmc-oa-opendata.s3.amazonaws.com/"
GRAPH = "125_2019_4955_Fig1_HTML.jpg"
CANVAS_SHA = "21b7293c13a778dd831d4d5d0416852a33d482b7c102a940296f0624df6be152"


def fetch(key, digest, cache=None):
    if cache:
        data = (cache / key.split("/")[-1]).read_bytes()
    else:
        with urlopen(HOST + key, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(key)
    return data


def save(name, rows, write):
    f = io.StringIO()
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    p = ROOT / name
    if write:
        p.write_text(f.getvalue())
    else:
        assert p.read_text() == f.getvalue(), name


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def image(data):
    return np.array(Image.open(io.BytesIO(data)).convert("RGB")).astype(int)


def risks(cache=None):
    a = image(fetch("PMC6731200.1/" + GRAPH, CANVAS_SHA, cache))[1102:]
    assert a.shape == (581, 661, 3)
    red, green, blue = np.moveaxis(a, -1, 0)
    masks = [
        (blue > red + 8) & (abs(red - green) < 12) & (green < 211),
        (red > green + 34) & (red > blue + 22) & (green < 177),
        (blue > green + 14) & (red > green + 9) & (blue > red + 2) & (green < 183),
    ]
    rows = []
    for arm, mask in zip(ARMS, masks, strict=True):
        previous = 0
        for interval in range(1, 9):
            x = round(106 + interval * (641 - 106) / 13)
            y, _ = np.where(mask[55:361, x - 2 : x + 3])
            assert len(y) > 1
            y = float(np.median(y)) + 55
            risk = (361 - y) / 307 * 0.12
            increment = (-np.log1p(-risk) + np.log1p(-previous)) * 1000
            assert increment >= 0
            rows.append(
                {
                    "arm": arm,
                    "half_year": interval,
                    "x_pixel": x,
                    "y_pixel": y,
                    "risk": risk,
                    "increment_per_1000": increment,
                }
            )
            previous = risk
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    save("development.csv", risks(args.cache), args.write)
