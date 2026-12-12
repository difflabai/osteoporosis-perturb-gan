"""Read public study metadata and reconstruct development data only.

SABRE (doi:10.1002/jbmr.4433) Tables 1,3 and Figure 1. The 2025 Table 3 is
doi:10.1093/jbmr/zjaf100. Validation fracture columns are not read here.
"""

import argparse
import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage
from scipy.signal import find_peaks

HERE = Path(__file__).resolve().parent
ORIG = "PMC9291617.1.xml"
REVIEW = "PMC12578277.1.xml"
IMAGE = "bmd-000.jpg"
HASHES = {
    ORIG: "d18c804c5798accada5b99a9081841b691092550442b19759fc29c7f1f34f2e6",
    REVIEW: "c4b617a3ac96b877506c099607ebeb8a45f2bde7736b00ec12fb14a8c76ab99a",
    IMAGE: "3de895cf2447db4054544773e2587cef55e29a996a9a5b1efbd7da2a38cb5226",
}
PANELS = ["all", "vertebral", "hip", "nonvertebral"]
MOA = {
    "B": "bisphosphonate",
    "S": "SERM",
    "D": "cathepsin-K",
    "G": "RANKL",
    "A": "PTH",
    "F": "fluoride",
    "C": "calcitonin",
    "R": "sequence",
}
# Ordered numbers in the article. Do not use outcome availability to assign treatments.
KEYS = [
    "bazedoxifene",
    "raloxifene",
    "risedronic acid",
    "arzoxifene",
    "ibandronic acid",
    "alendronic acid",
    "lasofoxifene",
    "ibandronic acid",
    "alendronic acid",
    "alendronic acid",
    "odanacatib",
    "alendronic acid",
    "zoledronic acid",
    "teriparatide",
    "denosumab",
    "zoledronic acid",
]
TRIALS = [
    "BZA",
    "MORE",
    "VERT-NA",
    "GENERATIONS",
    "IBAN-IV",
    "MEN",
    "PEARL",
    "BONE",
    "FIT-CF",
    "FIT-VF",
    "LOFT",
    "ALN-III",
    "HORIZON-PFT",
    "FPT",
    "FREEDOM",
    "HORIZON-RFT",
]
CLASSES = "SSBSBBSBBBDBBAGB"
OTHERS = [
    "tiludronic acid",
    "calcitonin",
    "PTH 1-84",
    "etidronic acid",
    "clodronic acid",
    "zoledronic acid",
    "abaloparatide",
    "sodium fluoride",
    "romosozumab to alendronate",
    "romosozumab to denosumab",
]
LABELS = [
    "Reginster-2001",
    "Chesnut-2000",
    "Greenspan-2007",
    "Watts-1990",
    "McCloskey-2004",
    "Reid-2018",
    "Miller-2016",
    "Riggs-1990",
    "ARCH",
    "FRAME",
]
COLORS = "BCAB BBAFRR".replace(" ", "")
MISSING = {"all": {6}, "vertebral": {12, 16}, "hip": {6}, "nonvertebral": {6}}


def verified(folder, filename):
    f = folder / filename
    if hashlib.sha256(f.read_bytes()).hexdigest() != HASHES[filename]:
        raise ValueError("Unexpected input " + filename)
    return f


def rows(folder, filename, index):
    root = ET.parse(verified(folder, filename))
    t = list(root.iter("table-wrap"))[index - 1]
    if t.findtext("label") != f"Table {index}":
        raise ValueError("Table order")
    return list(t.find(".//tbody").iter("tr"))


def cell(node):
    return " ".join("".join(node.itertext()).split()).replace("−", "-")


def held(folder):
    out = []
    for tr, name, key, k in zip(
        rows(folder, ORIG, 3), LABELS, OTHERS, COLORS, strict=True
    ):
        # Stop before the relative risks. The row order is sealed by the input hash.
        bmd = float(cell(tr[3]))
        out.append(
            {
                "sample": "other",
                "trial": name,
                "drug": key,
                "group": MOA[k],
                "bmd": bmd,
                "comparison": cell(tr[2]),
            }
        )
    for tr, name, key in zip(
        rows(folder, REVIEW, 3),
        ["ACTIVExtend", "FRAME", "ARCH"],
        ["abaloparatide to alendronate", OTHERS[-1], OTHERS[-2]],
        strict=True,
    ):
        if name not in cell(tr[0]):
            raise ValueError("Sequence mismatch")
        bmd = float(cell(tr[4]).split()[0])
        out.append(
            {
                "sample": "update",
                "trial": name,
                "drug": key,
                "group": MOA["R"],
                "bmd": bmd,
                "comparison": "sequential",
            }
        )
    return pd.DataFrame(out)


def chroma(rgb):
    red, green, blue = np.moveaxis(rgb.astype(float), -1, 0)
    return {
        "S": (blue - red > 49) & (blue - green > 28),
        "B": (red - blue > 93) & (green > blue + 25) & (red > green + 50),
        "D": (red - green > 96) & (blue - green > -2),
        "G": (red - green > 31) & (blue - green > 31),
        "A": (green - red > 42) & (green - blue > 12),
    }


def marker(mask, p, k, bmd):
    x = round([185, 1234.5, 193, 1248.5][p] + 130.5 * bmd)
    unit = [206.0, 239.0, 1106.5, 1014.0][p]
    scale = [586.0, 348.4, 209.0, 501.0][p]
    # Colors identify the class, the x coordinate identifies the comparison.
    # Exclude labels, legends and the horizontal reference line.
    h = mask[:, x - 6 : x + 7].sum(axis=1).astype(float)
    lo, hi = (49, 593) if p < 2 else (773, 1320)
    h[:lo] = 0
    h[hi:] = 0
    if p == 1 and x > 1602:
        h[:177] = 0
    if p == 0 and k == "S" and 451 <= x <= 500:
        h[474:] = 0
    if p == 3 and x > 1623:
        h[:856] = 0
    if p == 2 and x < 522:
        h[:897] = 0
    if k == "D":
        h[int(unit) - 3 : int(unit) + 4] = 0
    peaks = find_peaks(ndimage.gaussian_filter1d(h, 4.5), distance=17)[0]
    hits = sorted(
        [(h[y - 7 : y + 8].sum(), y) for y in peaks if h[y - 7 : y + 8].sum() >= 10],
        reverse=True,
    )
    if not hits:
        return None
    if len(hits) > 1 and hits[1][0] > 0.6 * hits[0][0]:
        raise ValueError("Ambiguous color peak")
    pixels, y = hits[0]
    return y, 1 + (unit - y) / scale, 2 / scale, pixels


def development(folder):
    pic = np.asarray(Image.open(verified(folder, IMAGE)).convert("RGB"))
    if pic.shape != (1416, 2088, 3):
        raise ValueError("Wrong panel dimensions")
    masks = chroma(pic)
    out = []
    checks = []
    for j, (tr, drug, name, k) in enumerate(
        zip(rows(folder, ORIG, 1), KEYS, TRIALS, CLASSES, strict=True), 1
    ):
        if j != int(cell(tr[0])):
            raise ValueError("Study order")
        bmd = float(cell(tr[3]))
        for p, endpoint in enumerate(PANELS):
            point = marker(masks[k], p, k, bmd)
            text = cell(tr[4 + p])
            if (point is None) != (j in MISSING[endpoint]):
                raise ValueError(f"Check marker {j}/{endpoint}")
            if not point:
                assert not text
                continue
            y, estimate, err, pixels = point
            ratio = float(text) if text else estimate
            if abs(ratio - estimate) > 0.025:
                raise ValueError(f"Table / figure mismatch for {j}/{endpoint}")
            out.append(
                {
                    "trial": name,
                    "drug": drug,
                    "group": MOA[k],
                    "endpoint": endpoint,
                    "bmd": bmd,
                    "ratio": ratio,
                    "table": bool(text),
                    "err": 0.0 if text else err,
                }
            )
            checks.append(
                {
                    "panel": endpoint,
                    "study_number": j,
                    "y": y,
                    "pixels": pixels,
                    "table_available": bool(text),
                    "difference": estimate - ratio if text else np.nan,
                    "pixel_sensitivity": err,
                }
            )
    return pd.DataFrame(out), pd.DataFrame(checks)


def save(name, frame, write):
    path = HERE / (name + ".csv")
    content = frame.to_csv(index=False, float_format="%.8g", lineterminator="\n")
    if write:
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError("Replay mismatch " + name)
    print(path.name, len(frame))


def cli(doc):
    p = argparse.ArgumentParser(description=doc)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    return p.parse_args()


if __name__ == "__main__":
    args = cli(__doc__)
    development_data, audit = development(args.folder)
    inputs = held(args.folder)
    save("markers", audit, args.write)
    save("validation_inputs", inputs, args.write)
    print(audit.groupby("panel").difference.agg(["size", "count", "min", "max"]))
