"""Read the 28 markers in a separate raster render and independently replay primary forecasts."""

import argparse
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage

from source import HERE, csv_file, document


def raster(cache):
    pdf = document(cache, "korall.pdf")
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / "page"
        subprocess.run(
            [
                "pdftoppm",
                "-f",
                "188",
                "-l",
                "188",
                "-r",
                "144",
                "-gray",
                "-png",
                "-singlefile",
                str(pdf),
                str(prefix),
            ],
            check=True,
        )
        with Image.open(prefix.with_suffix(".png")) as im:
            dark = np.array(im.convert("L")) < 140
    frame = pd.read_csv(HERE / "homes.csv")
    result = []
    for axis, variable in ((367, "ever_worn"), (709, "fall_coverage")):
        # Locate the horizontal ticks extending to the right of the vertical axis.
        tickmask = dark[305:1180, axis + 2 : axis + 7].sum(axis=1) >= 4
        components, n = ndimage.label(tickmask)
        assert n == 11
        ticks = np.array(
            [np.mean(np.flatnonzero(components == i)) + 305 for i in range(1, n + 1)]
        )
        # Erode thin vertical stems, leaving a solid core for each plotted dot.
        roi = dark[340:1060, axis + 8 : axis + 242]
        cores = ndimage.binary_erosion(roi, np.ones((3, 5)))
        labels, n = ndimage.label(cores)
        centers = []
        for i in range(1, n + 1):
            yy, xx = np.nonzero(labels == i)
            if len(xx) > 25:
                centers.append((xx.mean(), yy.mean() + 340))
        assert len(centers) == 14
        for i, (_, yp) in enumerate(sorted(centers), start=1):
            value = (ticks[-1] - yp) / (ticks[-1] - ticks[0])
            reference = frame.loc[frame.home == i, variable].item()
            assert abs(value - reference) < 0.003
            result.append(
                dict(
                    home=i,
                    measure=variable,
                    vector=reference,
                    raster=value,
                    difference_pp=100 * (value - reference),
                )
            )
    return pd.DataFrame(result)


def replay():
    homes = pd.read_csv(HERE / "homes.csv")
    forecasts = pd.read_csv(HERE / "forecasts.csv", keep_default_na=False)
    final = forecasts.query(
        "method=='particlegan' and variant=='primary' and seed=='both' and step==3000 and mass==.05"
    )
    assert len(final) == 18 and len(list((HERE / "weights").glob("*.npz"))) == 20
    for r in final.itertuples():
        means = []
        for seed in (22, 251):
            with np.load(HERE / "weights" / f"{r.fold}-primary-{seed}.npz") as archive:
                expected = (
                    homes
                    if r.fold == "all"
                    else homes[(homes.home - 1) % 4 != int(r.fold)]
                )
                assert set(archive["train_ids"]) == set(expected.home)
                if r.fold != "all":
                    assert int(r.target) not in set(archive["train_ids"])
                points = archive["draws_3000"]
                q = (r.ever_worn - archive["mean"][0]) / archive["sd"][0]
                order = np.argsort(abs(points[:, 0].astype(float) - q), kind="stable")
                y = (
                    points[order[:205], 1].astype(float) * archive["sd"][1]
                    + archive["mean"][1]
                )
                means.append(np.clip(y, 0, 1).mean())
        np.testing.assert_allclose(r.estimate, np.mean(means), atol=2e-9)
    print(f"Verified {len(final)} primary site and program forecasts.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(raster(a.cache), "raster_check.csv", a.write)
    replay()
