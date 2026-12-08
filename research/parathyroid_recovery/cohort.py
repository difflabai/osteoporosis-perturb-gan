"""Read the Basrah public workbook with a separate path for reserved outcomes."""

import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://ndownloader.figshare.com/files/64007263"
SHA = "2d6018400ccc53d669394eaf2ffa8708faa78cb1c810a079fe074d495a0dbf7e"
SHEET = "hungrey pth SI units"
BINARY = ["fractures", "osteoporosis", "osteitisfibrosa"]
FEATURES = ["age", "log_pth", "calcium", "phosphate", *BINARY]


def source(cache):
    path = cache / "source.xlsx"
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


def indicator(col):
    assert col.isin(["yes", "no"]).all()
    return col.eq("yes").astype(int)


def baseline(path):
    cols = {"PTH pmol/l": "pth", "calcium mmol/l": "calcium", "PO4 mmol/l": "phosphate"}
    frame = pd.read_excel(
        path, sheet_name=SHEET, usecols=["age", *cols, *BINARY]
    ).rename(columns=cols)
    assert len(frame) == 77 and (frame.pth.dropna() > 0).all()
    frame.insert(0, "id", np.arange(1, len(frame) + 1))
    order = sorted(
        frame.id, key=lambda i: hashlib.sha256(f"basrah-hbs-v1|{i}".encode()).digest()
    )
    frame["dev"] = frame.id.isin(order[:38])
    frame["log_pth"] = np.log(frame.pth)
    for col in BINARY:
        frame[col] = indicator(frame[col])
    frame[FEATURES] = frame[FEATURES].fillna(frame.loc[frame.dev, FEATURES].median())
    assert frame[FEATURES].notna().all().all()
    return frame


def outcomes(path, rows):
    ids = sorted(rows.id.tolist())
    allowed = set(ids)
    col = pd.read_excel(
        path,
        sheet_name=SHEET,
        usecols=["hungrybonesyndrome"],
        skiprows=lambda i: i > 0 and i not in allowed,
    ).iloc[:, 0]
    assert len(col) == len(ids)
    return rows.merge(
        pd.DataFrame({"id": ids, "hbs": indicator(col).to_numpy()}),
        on="id",
        validate="one_to_one",
    )


def inputs(dev, cls):
    part = dev.loc[dev.hbs.eq(cls)]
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
