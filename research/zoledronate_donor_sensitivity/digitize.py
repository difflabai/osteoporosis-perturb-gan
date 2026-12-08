"""Recover Figure 4B's donor points from the original publisher raster on page eight."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
PDF_SHA = "98ef3413691275713f24393e015187a9fe64249c3b1a93f32c95f89b1cf33725"
# Approximate starting centers for visibly overlapping silhouettes, in crop pixels.
# The optimizer adjusts both coordinates against the grayscale image.
OVERLAPS = {
    (309, 337): [(310, 333), (307, 342)],
    (505, 378): [(504, 377), (506, 380)],
    (397, 388): [(389, 385), (406, 391)],
    (223, 396): [(224, 388), (222, 405)],
    (532, 392): [(526, 388), (534, 391), (537, 398)],
    (338, 399): [(334, 401), (343, 398)],
    (176, 412): [(171, 405), (181, 419)],
}


def table(output, name, write):
    text = output.to_csv(index=False, float_format="%.8f", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(text)
    else:
        assert path.read_text() == text, name


def recover(pdf, write):
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == PDF_SHA
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            [
                "pdfimages",
                "-f",
                "8",
                "-l",
                "8",
                "-png",
                str(pdf),
                str(Path(tmp) / "figure"),
            ],
            check=True,
        )
        im = Image.open(Path(tmp) / "figure-000.png").convert("L")
        assert im.size == (1890, 1994)
        gray = np.array(im.crop((90, 690, 950, 1320)))
    mask = gray < 100
    mask[:150] = False
    mask[452:] = False
    mask[:, :117] = False
    mask[:, 735:] = False
    mask[411:, 560:] = False
    labels, n = ndimage.label(mask, structure=np.ones((3, 3)))
    assert n == 38
    results = []
    for label in range(1, n + 1):
        y, x = np.where(labels == label)
        key = (round(x.mean()), round(y.mean()))
        starts = OVERLAPS.get(key, [tuple(map(float, (x.mean(), y.mean())))])
        ymin, ymax, xmin, xmax = y.min() - 1, y.max() + 2, x.min() - 1, x.max() + 2
        ys, xs = np.mgrid[ymin:ymax, xmin:xmax]
        ink = 1 - gray[ymin:ymax, xmin:xmax] / 255
        other = labels[ymin:ymax, xmin:xmax]
        eligible = (other == 0) | (other == label)

        def residual(v, xs=xs, ys=ys, ink=ink, eligible=eligible):
            distances = [np.hypot(xs - cx, ys - cy) for cx, cy in v[:-1].reshape(-1, 2)]
            coverage = np.clip(v[-1] + 0.5 - np.min(distances, axis=0), 0, 1)
            return (coverage - ink)[eligible]

        initial = np.r_[np.ravel(starts), 9.2]
        lo = initial - 4
        hi = initial + 4
        lo[-1], hi[-1] = 8.9, 9.6
        sol = least_squares(residual, initial, bounds=(lo, hi))
        assert sol.success
        for cx, cy in sol.x[:-1].reshape(-1, 2):
            results.append((label, len(starts), cx, cy, sol.x[-1]))
    data = pd.DataFrame(
        results,
        columns=["blob", "markers_in_blob", "pixel_x", "pixel_y", "fitted_radius"],
    )
    # Fit axis calibration to centers of five labeled tick marks on each scale.
    xcal = np.polyfit([106, 276.5, 447.5, 618, 788.5], [0, 5, 10, 15, 20], 1)
    ycal = np.polyfit([72, 186, 299.5, 413.5, 527], [2, 1, 0, -1, -2], 1)
    data["baseline_eroded_pct"] = np.polyval(xcal, data.pixel_x)
    data["log10_ic50"] = np.polyval(ycal, data.pixel_y)
    data["ic50_um"] = 10**data.log10_ic50
    data = data.sort_values(["pixel_x", "pixel_y"]).reset_index(drop=True)
    data.insert(0, "point", [f"P{i + 1:02}" for i in range(len(data))])
    # These identifiers refer to plot marks, not linked clinical IDs.
    baseline = data.baseline_eroded_pct.round(1)
    fold_by_baseline = {v: i % 3 for i, v in enumerate(sorted(set(baseline)))}
    data["fold"] = baseline.map(fold_by_baseline)
    assert len(data) == 46 and (data.fitted_radius.between(8.9, 9.6)).all()
    table(data, "points.csv", write)
    for fold in range(3):
        cols = ["point", "baseline_eroded_pct", "log10_ic50"]
        table(data.loc[data.fold != fold, cols], f"source_{fold}.csv", write)
        table(data.loc[data.fold == fold, cols[:2]], f"inputs_{fold}.csv", write)
    print(
        data[["baseline_eroded_pct", "ic50_um"]].corr(method="spearman").iloc[0, 1],
        data.ic50_um.min(),
        data.ic50_um.max(),
        data.fold.value_counts().to_dict(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    recover(args.pdf, args.write)
