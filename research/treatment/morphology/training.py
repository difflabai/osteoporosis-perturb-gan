"""Read only the development figure from AlMuraikhi et al., Figure 1."""

import argparse
import hashlib
import io
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent


def decode(path):
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "28c117e6cb3acc64e316544ebec3b3800ed1d33772e9c94001c989053541d4ce"
    )
    with tempfile.TemporaryDirectory() as td:
        prefix = Path(td) / "figure"
        subprocess.run(
            ["pdfimages", "-f", "4", "-l", "4", "-png", path, prefix], check=True
        )
        raw = prefix.with_name("figure-000.png").read_bytes()
    return np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"), dtype=int)


def profile(a):
    assert a.shape == (1295, 1949, 3)
    # Centers of 74 tick marks. First one is vehicle, the rest follow signal.txt.
    dark = a[887].mean(1) < 128
    edges = np.where(np.diff(np.r_[0, dark, 0]))[0].reshape(-1, 2)
    x = (edges[edges[:, 0] > 126].sum(axis=1) - 1) / 2
    assert len(x) == 74 and np.all((np.diff(x) > 22) & (np.diff(x) < 26))
    # Tick centers at 0, 50, ... 250 percent. 100% reference line is thick.
    slope, intercept = np.polyfit(
        [879, 771, 663, 555.5, 448.5, 340], np.arange(6) * 0.5, 1
    )
    rows = []
    names = (HERE / "signal.txt").read_text().splitlines()
    for number, (name, c) in enumerate(zip(names, np.rint(x[1:]).astype(int)), 1):
        # Identify broad fill by the color well inside each bar. Narrow stems,
        # stars and isolated antialiased edges on the reference line are skipped.
        color = np.median(a[851:866, c - 6 : c + 7], axis=(0, 1))
        close = np.abs(a[:, c - 9 : c + 10] - color).max(axis=2) < 42
        runs = (close.sum(axis=1) >= 12).astype(int)
        y = int(np.flatnonzero(np.convolve(runs, np.ones(5), mode="valid") == 5)[0])
        assert 400 < y < 855
        # Short regions of full-width color can terminate at the reference
        # line. Here the broad fill must be visible above the dark stroke.
        if 656 <= y <= 668 and runs[655]:
            y = int(np.flatnonzero(runs[648:656])[0] + 648)
        unclear = 656 <= y <= 668
        y_used = 663 if unclear else y
        rows.append((number, name, c, y, unclear, y_used, slope * y_used + intercept))
    assert len(rows) == 73
    return pd.DataFrame(
        rows, columns=["number", "name", "x", "y", "obscured", "y_used", "alp"]
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    data = profile(decode(args.folder / "PMC6249887.1.pdf"))
    out = HERE / "training.csv"
    csv = data.to_csv(index=False, float_format="%.9g")
    if args.write:
        out.write_text(csv)
    else:
        assert out.read_text() == csv
    print(data.obscured.sum(), data.alp.describe().to_dict())
