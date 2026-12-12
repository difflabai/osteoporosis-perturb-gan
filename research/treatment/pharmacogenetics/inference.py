"""Validate the sources and preserve exact forecasts outside the repository."""

import argparse
import hashlib
import os
from pathlib import Path

import pandas as pd

from predict import fit_all
from source import HERE, load, save


def store(rows, folder, write):
    path = folder.resolve() / "bp-held-local.csv"
    assert HERE.parents[2] not in path.parents
    data = rows.to_csv(index=False, float_format="%.13g").encode()
    digest = hashlib.sha256(data).hexdigest()
    if write or not path.exists():
        tmp = path.with_suffix(".part")
        fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        tmp.replace(path)
    else:
        assert path.read_bytes() == data
    save(
        "digests.csv", pd.DataFrame([{"row_count": len(rows), "sha256": digest}]), write
    )
    print("local predictions", len(rows), digest)


def read(folder):
    hashes = pd.read_csv(HERE / "digests.csv")
    path = folder / "bp-held-local.csv"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == hashes.sha256.item()
    forecast = pd.read_csv(path)
    assert len(forecast) == hashes.row_count.item()
    return forecast


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    predicted, settings = fit_all(load(a.cache))
    save("coefficients.csv", settings, a.write)
    store(predicted, a.cache, a.write)
