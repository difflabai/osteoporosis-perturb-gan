"""Read mean heights in the published mouse panels, preserving axis breaks."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
HASHES = {
    "1": "db1874a9d7c3ea0dba34789aa9779276df567ccc4c076c884d1ea7588a430887",
    "2": "9fcb9c403717823dafe2c7f67ef015617fb83cb5b81e9261532bd8ad4f178442",
}
# Panel-specific vertical axis position (left), rough y coordinates of top and bottom
# labeled ticks, maximum label, tick count, treatment centers and top search rows.
LAYOUT = {
    "1B": [
        1215,
        60,
        482,
        150,
        4,
        [1244, 1289, 1334, 1379, 1423, 1468],
        [199, 182, 184, 234, 150, 264],
    ],
    "1C": [
        1686,
        55,
        480,
        150,
        4,
        [1751, 1791, 1828, 1868, 1905, 1945],
        [177, 187, 189, 209, 165, 266],
    ],
    "1E": [175, 1488, 1910, 80, 5, [217, 281, 348, 413], [1614, 1629, 1681, 1753]],
    "1F": [765, 1485, 1910, 100, 6, [810, 875, 939, 1006], [1676, 1684, 1657, 1592]],
    "2B": [1003, 278, 446, 3, 4, [1080, 1125, 1170, 1217], [156, 250, 406, 393]],
    "2C": [1409, 86, 446, 3, 4, [1485, 1530, 1577, 1622], [242, 402, 421, 432]],
    "2D": [146, 790, 1150, 2.5, 6, [220, 265, 312, 357], [912, 1010, 1076, 1114]],
    "2E": [574, 790, 1150, 40, 5, [651, 696, 741, 786], [877, 1020, 1063, 1074]],
    "2F": [997, 790, 1150, 25, 6, [1072, 1118, 1163, 1208], [892, 1029, 1095, 1091]],
    "2G": [1434, 781, 1144, 150, 4, [1509, 1556, 1601, 1645], [946, 1086, 1121, 1144]],
    "2H": [154, 1524, 1887, 25, 6, [231, 276, 321, 368], [1675, 1805, 1835, 1855]],
    "2I": [619, 1718, 1887, 40, 3, [696, 741, 788, 833], [1605, 1686, 1791, 1887]],
    "2J1": [1101, 1524, 1887, 3, 4, [1138, 1161, 1187, 1210], [1596, 1733, 1752, 1776]],
    "2J3": [1101, 1524, 1887, 3, 4, [1264, 1289, 1313, 1336], [1605, 1714, 1752, 1780]],
}
# The first two bars cross the break in B and I. Use only printed upper ticks.
UPPER = {
    "2B": ([84, 131, 179, 226], [40, 30, 20, 10]),
    "2I": ([1525, 1582, 1639], [1500, 1000, 500]),
}
KEYS = [
    "resting_metabolic",
    "stimulated_metabolic",
    "TRAP_count",
    "suppression",
    "TRAF6",
    "NFATC1",
    "RELA",
    "TNFRSF11A",
    "TNFSF11",
    "CTSK",
    "MMP2",
    "MMP9",
    "EPHX2_day1",
    "EPHX2_day3",
]
MARKERS = KEYS[4:12]
DOSES = (0.0, 0.1, 1.0, 10.0)
SHIFTS = 2


def save(name, x, write):
    f = HERE / (name + ".csv")
    s = x.to_csv(index=False, float_format="%.9g", lineterminator="\n")
    if write:
        f.write_text(s)
    elif not f.exists() or f.read_text() != s:
        raise ValueError("Replay mismatch " + name)
    print(name, len(x))


def images(folder):
    out = {}
    for k, digest in HASHES.items():
        f = folder / f"plate{k}.jpg"
        if hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            raise ValueError(f)
        # Dark horizontal strokes have low maximum RGB even on red or blue.
        with Image.open(f) as im:
            out[k] = np.asarray(im.convert("RGB")).max(axis=2)
    return out


def line(img, x0, x1, y):
    i = round(y)
    z = img[i - 7 : i + 8, x0:x1].mean(1)
    j = int(np.argmin(z))
    if z[j] >= 210 or not 0 < j < len(z) - 1:
        raise ValueError("unresolved stroke", x0, i)
    return int(i + j - 7)


def ticks(img, axis, guess, labels):
    rows = [line(img, axis - 10, axis - 3, t) for t in guess]
    if not np.all(np.diff(rows) > 0):
        raise ValueError("tick order")
    slope, intercept = np.polyfit(rows, labels, 1)
    residual = max(abs(np.polyval([slope, intercept], rows) - labels)) / abs(slope)
    if slope >= 0 or residual > 2:
        raise ValueError("calibration", rows, residual)
    return rows, slope, intercept, residual


def read(folder):
    bands = []
    bars = []
    plates = images(folder)
    for (key, layout), mark in zip(LAYOUT.items(), KEYS, strict=True):
        a, t, b, top, n, centers, initial = layout
        im = plates[key[0]]
        opts = {"base": (np.linspace(t, b, n), np.linspace(top, 0, n))}
        if key in UPPER:
            opts["upper"] = UPPER[key]
        scales = {}
        for region, (guess, values) in opts.items():
            loc, m, c, err = ticks(im, a, guess, values)
            scales[region] = (m, c)
            bands.append(
                {
                    "panel": key,
                    "region": region,
                    "px": " ".join(map(str, loc)),
                    "labels": " ".join(map(str, values)),
                    "slope": m,
                    "intercept": c,
                    "max_error_px": err,
                }
            )
        doses = (0.0, 0.1, 1.0, 5.0, 10.0, 100.0) if len(centers) == 6 else DOSES
        w = 3 if "J" in key else 8
        for i, (x, r, dose) in enumerate(zip(centers, initial, doses, strict=True)):
            y = line(im, x - w, x + w, r)
            region = "upper" if key in UPPER and i <= 1 else "base"
            m, c = scales[region]
            height = max(0.0, m * y + c)
            floor = top if region == "upper" else 0.0
            if height < floor:
                raise ValueError("bar inconsistent with break")
            bars.append(
                {
                    "panel": key,
                    "measurement": mark,
                    "um": dose,
                    "column": x,
                    "row": y,
                    "region": region,
                    "estimate": height,
                    "lower": max(floor, height + SHIFTS * m),
                    "upper": height - SHIFTS * m,
                }
            )
    return pd.DataFrame(bands), pd.DataFrame(bars)


def changes(x):
    out = []
    for (panel, k), data in x.groupby(["panel", "measurement"], sort=False):
        ref = data.loc[data.um.eq(0)].squeeze()
        if not ref.lower > 0:
            raise ValueError("missing reference")
        for r in data[data.um > 0].itertuples():
            lower = r.lower / ref.upper
            upper = r.upper / ref.lower
            out.append(
                {
                    "panel": panel,
                    "measurement": k,
                    "um": r.um,
                    "relative": r.estimate / ref.estimate,
                    "minimum": lower,
                    "maximum": upper,
                    "below": upper < 1,
                    "above": lower > 1,
                }
            )
    return pd.DataFrame(out)


def gate(d):
    x = d.pivot(
        index="um", columns="measurement", values=["relative", "maximum", "minimum"]
    )
    v = x["relative"]["stimulated_metabolic"]
    e = x["relative"]["TRAP_count"]
    return (
        pd.DataFrame(
            {
                "um": v.index,
                "viability_ratio": v,
                "fraction_fewer": 1 - e,
                "min_fewer": 1 - x["maximum"]["TRAP_count"],
                "max_fewer": 1 - x["minimum"]["TRAP_count"],
                "count_pass": e <= 0.75,
                "viability_pass": v >= 0.90,
            }
        )
        .dropna()
        .reset_index(drop=True)
    )


def main(args):
    bands, x = read(args.folder)
    d = changes(x)
    g = gate(d)
    for k, t in [
        ("calibration", bands),
        ("height", x),
        ("effect", d),
        ("cell_check", g),
    ]:
        save(k, t, args.write)
    print(g.round(4).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    main(p.parse_args())
