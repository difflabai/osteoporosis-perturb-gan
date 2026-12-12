"""Read the donor panels of Price et al., J Mol Endocrinol (2025), Fig. 4.
doi:10.1530/JME-24-0143. CC BY 4.0. No erosion data read here.
"""

import argparse
import hashlib
import itertools
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import find_objects, label

from probes import ASSAY, HERE, save

SHA = "08c07c8fa33b50e3777e3e0888fa1e1789e67ae077bf89019f70c5300f235770"
# Checked against placement on the rendered page. Always the right-hand
# (donor summary) panel. All y axes linear from zero to two.
PANELS = {
    "4-CMTB": ("4B", "FFAR2", 4, 240, 245, 4),
    "TUG-891": ("4D", "FFAR4", 6, 239, 256, 5),
    "zaprinast": ("4H", "GPR35", 39, 240, 263, 4),
    "DL-175": ("4J", "GPR84", 1, 238, 263, 3),
}


def images(source, page, ids):
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA:
        raise ValueError("Use the published PMC PDF version 1")
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        subprocess.run(
            [
                "pdfimages",
                "-f",
                str(page),
                "-l",
                str(page),
                "-png",
                str(source),
                str(p / "image"),
            ],
            check=True,
        )
        return {
            k: np.asarray(
                Image.open(p / f"image-{k:03}.png").convert("RGB"), dtype=float
            )
            for k in ids
        }


def read_lines(z, threshold=65):
    r = z[:, :, 0]
    red = (r - z[:, :, 1:].max(2) > threshold) & (r > 95)
    axis = (z.max(axis=2) < 100).sum(axis=1) > z.shape[1] * 0.55
    base = np.flatnonzero(axis)
    assert len(base) > 0 and np.ptp(base) <= 4 and base[0] > z.shape[0] * 0.88
    cols = []
    for (s,) in find_objects(label(red.any(0))[0]):
        if s.stop - s.start <= 15:
            continue
        y = np.where(red[:, s])[0]
        assert np.ptp(y) < 6
        cols.append([s.start, s.stop - 1, y.mean()])
    if len(cols) != 3:
        raise ValueError("Expected three unbroken horizontal summary lines")
    if not all(
        u < z.shape[1] * q < v
        for (u, v, _), q in zip(cols, [0.2, 0.5, 0.8], strict=True)
    ):
        raise ValueError("Unexpected horizontal positions")
    # Verify the endpoints of five ticks using the left edge of the ordinate.
    ticks = np.flatnonzero((z[:, :7].max(2) < 115).sum(1) >= 5)
    spans = find_objects(label(np.isin(np.arange(len(z)), ticks))[0])
    centers = np.array([0.5 * (a.start + a.stop - 1) for (a,) in spans])
    assert len(centers) == 5 and np.ptp(np.diff(centers)) <= 3, (centers, z.shape)
    assert abs(base.mean() - centers[-1]) < 2
    return base.mean(), centers[0], np.array(cols)[:, 2]


def reduction(base, vehicle, agonist, eps=2):
    # Common axis displacement for both readings.
    def drop(z, v, a):
        if z <= max(v, a):
            raise ValueError("Nonpositive reference height")
        return 100 * (1 - (z - a) / (z - v))

    vals = [
        drop(base + u, vehicle + v, agonist + w)
        for u, v, w in itertools.product([-eps, eps], repeat=3)
    ]
    return drop(base, vehicle, agonist), min(vals), max(vals)


def hci(pdf):
    panels = images(pdf, 9, [v[2] for v in PANELS.values()])
    data = []
    for k in ASSAY:
        panel, target, i, h, w, dots = PANELS[k]
        image = panels[i]
        assert image.shape == (h, w, 3)
        zero, top, rows = read_lines(image)
        for cutoff in (50, 80):
            b, t, r = read_lines(image, cutoff)
            np.testing.assert_allclose(
                np.r_[b, t, r], np.r_[zero, top, rows], atol=0.65
            )
        medians = 2 * (zero - rows) / (zero - top)
        row = {
            "name": k,
            "target": target,
            "panel": panel,
            "image": i,
            "visible_per_group": dots,
            "top_y": top,
            "zero_y": zero,
        }
        for label_, m, y in zip(
            ["vehicle", "agonist", "combination"], medians, rows, strict=True
        ):
            row[label_ + "_y"] = y
            row[label_] = m
            if label_ != "vehicle":
                for key, val in zip(
                    ["drop_pct", "low", "high"],
                    reduction(zero, rows[0], y),
                    strict=True,
                ):
                    row[label_ + "_" + key] = val
        data.append(row)
    x = pd.DataFrame(data)
    x["rank"] = x.agonist_drop_pct.rank(ascending=False)
    x["best_rank"] = [
        1 + (x.agonist_low > r.agonist_high).sum() for r in x.itertuples()
    ]
    x["worst_rank"] = [
        4 - (x.agonist_high < r.agonist_low).sum() for r in x.itertuples()
    ]
    return x


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    x = hci(args.pdf)
    save(HERE, "imaging.csv", x, args.write)
    print(
        x[
            [
                "name",
                "panel",
                "agonist_drop_pct",
                "agonist_low",
                "agonist_high",
                "combination_drop_pct",
                "rank",
                "best_rank",
                "worst_rank",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
