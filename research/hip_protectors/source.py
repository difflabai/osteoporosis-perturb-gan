"""Read the per-home hip-protector measurements and trial PDFs."""

import argparse
import hashlib
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np
import pandas as pd
from lxml import etree

HERE = Path(__file__).resolve().parent
FILES = {
    "korall.pdf": (
        "https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/17240/etd10038_AKorall.pdf",
        "369d5882ce2b54f6850ab3e9c9792b1a41c6b990e3fb1c6f1caf526ecffc695c",
    ),
    "hamburg.pdf": (
        "https://ediss.sub.uni-hamburg.de/bitstream/ediss/633/1/Dissertation.pdf",
        "193e074b69c1ddfb585fd644d90c9fd53eff1efc0849a7e25cd8e1d142e03689",
    ),
    "norway.pdf": (
        "https://steripolar.fi/app/uploads/2021/08/bentzen-hege-risk-of-hip-fractures-in-soft--protected-injury-prevention.pdf",
        "92e98938387c84c29fa21b4bed26602e842bf5e8b113b1297a00f74cc80f77cc",
    ),
}


def document(cache, name):
    path = cache / name
    url, digest = FILES[name]
    if path.exists():
        data = path.read_bytes()
    else:
        req = Request(
            url, headers={"User-Agent": "DiffLab-Research/1.0", "Accept": "*/*"}
        )
        with urlopen(req, timeout=60) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Source differs for {name}")
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    return path


def csv_file(frame, name, write):
    path = HERE / name
    data = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n").encode()
    if write:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError(f"{name} differs from recomputation")


def numbers(value):
    return np.array(
        [
            float(v)
            for v in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", value)
        ]
    )


def homes(cache):
    path = document(cache, "korall.pdf")
    with tempfile.TemporaryDirectory() as tmp:
        svg = Path(tmp) / "homes.svg"
        subprocess.run(
            ["pdftocairo", "-f", "188", "-l", "188", "-svg", str(path), str(svg)],
            check=True,
        )
        root = etree.parse(str(svg))
    axes = []
    for line in root.xpath('//*[local-name()="path" and @stroke-width="0.5"]'):
        xy = numbers(line.get("d")).reshape(-1, 2)
        if np.ptp(xy[:, 1]) > 400 and np.ptp(xy[:, 0]) < 0.01:
            a, _, _, d, e, f = numbers(line.get("transform"))
            axes.append(
                (a * xy[0, 0] + e, max(d * xy[:, 1] + f), min(d * xy[:, 1] + f))
            )
    assert len(axes) == 2
    dots = []
    for mark in root.xpath(
        '//*[local-name()="path" and starts-with(@fill,"rgb(13.") and @d]'
    ):
        points = numbers(mark.get("d").split("Z")[0]).reshape(-1, 2)
        assert len(points) == 8 and np.allclose(
            np.ptp(points, axis=0), 6.168, atol=0.02
        )
        dots.append((points.min(axis=0) + points.max(axis=0)) / 2)
    dots = np.array(sorted(dots, key=lambda xy: xy[0]))
    assert len(dots) == 28
    rows = {}
    for (x0, bottom, top), panel, name in zip(
        sorted(axes), np.split(dots, 2), ("ever_worn", "fall_coverage")
    ):
        assert np.all(np.diff(panel[:, 0]) > 7)
        np.testing.assert_array_equal(
            np.rint((panel[:, 0] - x0) / 8.173), np.arange(1, 15)
        )
        rows[name] = (bottom - panel[:, 1]) / (bottom - top)
    return pd.DataFrame(dict(home=np.arange(1, 15), **rows))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    csv_file(homes(a.cache), "homes.csv", a.write)
