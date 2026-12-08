"""Read the São Paulo dialysis biopsy workbook with a separate path for reserved outcomes."""

import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://ndownloader.figshare.com/files/59578901"
SHA = "2013b1e2d03fab2ea448404752c7e931e0edbfe34405b4b1881a77b078ad4315"
SHEET = "data sheet"
BINARY = ["surgery"]
FEATURES = ["log_pth", "log_ap", "age", *BINARY]


def source(cache):
    path = cache / "KI sheet for sharing.xlsx"
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        with urlopen(URL, timeout=60) as response:
            content = response.read()
        assert hashlib.sha256(content).hexdigest() == SHA
        temp = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            temp.write_bytes(content)
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    return path


def baseline(path):
    names = {"n": "id", "PTH": "pth", "AP": "ap", "previous PTX": "surgery"}
    frame = pd.read_excel(path, sheet_name=SHEET, usecols=["age", *names]).rename(
        columns=names
    )
    np.testing.assert_array_equal(frame.id, np.arange(1, 77))
    assert frame.pth.gt(0).all() and frame.ap.gt(0).all()
    assert frame.surgery.isin([0, 1]).all()
    frame["stratum"] = np.select(
        [frame.pth < 130, frame.pth <= 600], ["low", "middle"], default="high"
    )
    digest = frame.id.map(
        lambda i: hashlib.sha256(f"dialysis-turnover-v1|{i}".encode()).hexdigest()
    )
    frame["dev"] = digest.groupby(frame.stratum).rank().astype(int).mod(2).eq(1)
    frame["log_pth"] = np.log(frame.pth)
    frame["log_ap"] = np.log(frame.ap)
    frame[FEATURES] = frame[FEATURES].fillna(frame.loc[frame.dev, FEATURES].median())
    assert frame[FEATURES].notna().all().all() and frame.dev.sum() == 38
    return frame


def outcomes(path, rows):
    ids = set(rows.id)
    names = {
        "n": "id",
        "T": "turnover",
        "M": "mineralization",
        "V": "volume",
        "BFR/BS": "formation",
        "Mlt": "mineral_lag",
        "Renal OR": "diagnosis",
        "BV/TV": "bone_volume",
    }
    cells = pd.read_excel(
        path,
        sheet_name=SHEET,
        usecols=list(names),
        skiprows=lambda i: i > 0 and i not in ids,
    ).rename(columns=names)
    assert set(cells.id) == ids and cells.turnover.isin([0, 1, 2]).all()
    cells["low_turnover"] = cells.turnover.eq(0).astype(int)
    return rows.merge(cells, on="id", validate="one_to_one")


def inputs(dev, cls):
    part = dev.loc[dev.low_turnover.eq(cls)]
    x = part[FEATURES].to_numpy(float)
    ids = part.id.to_numpy(dtype=np.int64)
    varying = x.max(0) > x.min(0)
    digest = hashlib.sha256(
        ids.astype("<i8").tobytes() + x.astype("<f8").tobytes()
    ).hexdigest()
    return x[:, varying], ids, digest


def table(data, name, write):
    text = data.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(text)
    else:
        assert text == path.read_text(), name
