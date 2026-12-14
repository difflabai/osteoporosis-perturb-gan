"""Quantify Dhaliwal et al. Supplementary Figures 1, 2 and 3 at native resolution."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
FILE = "41598_2018_34511_MOESM1_ESM.pdf"
FROZEN = {
    "forecasts.csv": "436e266f4996fbff82c0074d35a1b17132cd79c299807bdfbfa8374be0445325",
    "../../rounds/2026-12-12-morphology/picks.json": "7be66014ee9a1a083b7cdbeda3d3c3557cc292d836ccd5913dfc76f50e500bce",
}
# x start, x end, y top, y zero, y of the tick at one untreated unit.
BOUNDS = {
    "alp": [
        (129, 853, 33, 336, 185),
        (136, 823, 506, 848, 780),
        (127, 834, 1013, 1283, 1206),
    ],
    "mts0": [
        (122, 823, 20, 313, 118),
        (156, 823, 481, 813, 647),
        (114, 821, 970, 1240, 1098),
    ],
    "mts14": [
        (135, 836, 26, 319, 172),
        (142, 848, 492, 801, 647),
        (110, 860, 975, 1261, 1070),
    ],
}
# Read the labels, not the captions' ranges. 0 means NT. -1 is a single
# oxamflatin label which cannot be assigned to either duplicate table row.
LABELS = [
    [0, *range(1, 30)],
    [0, *range(30, 54)],
    [0, 54, 55, -1, 59, 60, 61, 62, 63, 64, 58, *range(65, 85)],
]


def verify(folder):
    for relative, expected in FROZEN.items():
        assert hashlib.sha256((HERE / relative).read_bytes()).hexdigest() == expected
    path = folder / FILE
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "8fc3227926ae8fe3db05714784c615f6bd17e80e359b5fa4ff1cedff2056abcd"
    )
    return path


def digitize(gray, bounds):
    x, e, t, y, one = bounds
    assert (gray[y, x:e] < 100).mean() > 0.99
    assert gray[one, x + 5] < 100
    base = gray[y - 1, x : e + 1]
    fill = (base >= 190) & (base < 245)
    spans = np.flatnonzero(np.diff(np.r_[0, fill, 0])).reshape(-1, 2) + x
    bars = []
    for l, r in spans:
        if r - l < 10:
            continue
        strip = gray[t + 2 : y, l:r]
        # A black top edge covers the width of the bar. The error cap and
        # vertical stem are narrower. Require exactly one valid edge.
        edge = np.where((strip < 100).mean(axis=1) > 0.8)[0] + t + 2
        assert len(edge) == 1
        top = int(edge[0])
        bars.append((l, r - 1, top))
    assert abs(bars[0][2] - one) <= 1
    centers = np.array([(l + r) / 2 for l, r, _ in bars])
    assert np.ptp(np.diff(centers)) <= 2
    return bars


def extract(folder):
    path = verify(folder)
    table = (
        pd.read_csv(HERE / "parents.csv")
        .query("series=='epigenetic'")
        .set_index("number")
    )
    names = table.name.to_dict() | {0: "NT", -1: "Oxamflatin (56 or 57)"}
    readings = []
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(
            ["pdfimages", "-f", "2", "-l", "4", "-png", path, Path(td) / "bar"],
            check=True,
        )
        for k, (measure, axes) in enumerate(BOUNDS.items()):
            rgb = Image.open(Path(td) / f"bar-{2 * k:03d}.png").convert("RGB")
            alpha = Image.open(Path(td) / f"bar-{2 * k + 1:03d}.png").convert("L")
            gray = np.asarray(
                Image.composite(
                    rgb, Image.new("RGB", rgb.size, "white"), alpha
                ).convert("L")
            )
            for panel, labels, bounds in zip("ABC", LABELS, axes, strict=True):
                if measure == "alp":
                    labels = [n for n in labels if n not in (5, 14, 19, 35, 51)]
                bars = digitize(gray, bounds)
                zero = bounds[3]
                nt = zero - bars[0][2]
                for n, (l, r, top) in zip(labels, bars, strict=True):
                    h = zero - top
                    readings.append(
                        (
                            measure,
                            k + 1,
                            panel,
                            n,
                            names[n],
                            l,
                            r,
                            top,
                            zero,
                            nt,
                            h / nt,
                            max(0, h - 2) / nt,
                            (h + 2) / nt,
                            max(0, h - 2) / (nt + 2),
                            (h + 2) / (nt - 2),
                        )
                    )
    df = pd.DataFrame(
        readings,
        columns=[
            "measure",
            "figure",
            "panel",
            "number",
            "name",
            "left",
            "right",
            "top",
            "baseline",
            "nt_pixels",
            "ratio",
            "low",
            "high",
            "low_both",
            "high_both",
        ],
    )
    measured = df[df.number > 0]
    wide = measured.pivot(index="number", columns="measure", values="ratio")
    for col in ["low", "high", "low_both", "high_both"]:
        wide = wide.join(
            measured.pivot(index="number", columns="measure", values=col).add_suffix(
                "_" + col
            )
        )
    wide = table[["name", "in_article"]].join(wide)
    ids = pd.read_csv(HERE / "coverage.csv").query(
        "series=='epigenetic' and excluded.isna()", engine="python"
    )
    wide["prediction"] = wide.index.isin(ids.number.astype(int))
    wide["warning"] = np.where(
        wide.alp.isna(),
        "absent",
        np.where(
            wide.alp_high <= 0.70,
            "yes",
            np.where(wide.alp_low > 0.70, "no", "uncertain"),
        ),
    )
    wide["low_mts"] = np.where(
        wide[["mts0", "mts14"]].isna().any(axis=1),
        "absent",
        np.where(wide[["mts0", "mts14"]].min(1) < 0.7, "yes", "no"),
    )
    assert wide.mts0.count() == wide.mts14.count() == 82
    assert wide.alp.count() == 77 and wide.prediction.sum() == 50
    assert wide.loc[53, "name"] == "CAY10603"
    assert wide.loc[58, "name"].startswith("2′")
    assert wide.loc[[56, 57], ["alp", "mts0", "mts14"]].isna().all().all()
    return df, wide.reset_index()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    df, wide = extract(args.folder)
    for name, table in [("readings", df), ("responses", wide)]:
        path = HERE / (name + ".csv")
        data = table.to_csv(index=False, float_format="%.12g")
        if args.write:
            path.write_text(data)
        else:
            assert path.read_text() == data
    print(wide.groupby(["prediction", "warning", "low_mts"]).size())
    print(
        wide.loc[
            (wide.low_mts == "yes") | (wide.warning == "yes"),
            ["number", "name", "prediction", "alp", "mts0", "mts14"],
        ]
        .round(3)
        .to_string(index=False)
    )
