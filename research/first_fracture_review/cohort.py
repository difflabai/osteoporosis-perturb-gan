"""Load baseline records, then expose follow-up only for requested rows."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
HORIZON = 1826
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC4393307.1/pone.0118178.s001.dta"
SHA = "b67b985f52f12403ad659b3fc217edc759ba5a1c5e1e6c4f706c5fdbc437eb60"
FEATURES = ["Age", "BMI", "CORTIS"]
OUTCOMES = ["time", "fracture", "fracture_femur"]


def source(cache):
    path = cache / "patients.dta"
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with urlopen(URL, timeout=45) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != SHA:
            raise ValueError("Stata source changed")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Stata source hash mismatch")
    return path


def baseline(cache):
    data = pd.read_stata(
        source(cache), columns=["id", "group", *FEATURES], convert_categoricals=False
    )
    assert data.id.is_unique and data.id.notna().all() and len(data) == 1208
    data.index.name = "source_row"
    data["fold"] = [
        int(hashlib.sha256(str(int(v)).encode()).hexdigest()[:8], 16) % 4
        for v in data.id
    ]
    data["BMI"] = data.BMI.where(data.BMI.between(10, 70))
    assert set(data.CORTIS) == {0, 1} and data.groupby("group").size().tolist() == [
        604,
        604,
    ]
    return data.drop(columns="id")


def outcomes(cache, rows):
    y = (
        pd.read_stata(source(cache), columns=OUTCOMES, convert_categoricals=False)
        .loc[rows]
        .copy()
    )
    assert set(y.fracture.unique()) <= {0, 1} and y.time.gt(0).all()
    y["event"] = y.fracture.eq(1) & y.time.le(HORIZON)
    y["known"] = y.event | y.time.ge(HORIZON)
    y["femur"] = y.event & y.fracture_femur.eq(1)
    return y


def split(cache, fold):
    data = baseline(cache)
    training = data[(data.group == 1) & (data.fold != fold)].copy()
    target = data[(data.group == 3) | ((data.group == 1) & (data.fold == fold))].copy()
    assert training.index.intersection(target.index).empty
    y = outcomes(cache, training.index)
    median = training.BMI.median()
    training["BMI"] = training.BMI.fillna(median)
    target["BMI"] = target.BMI.fillna(median)
    raw = np.column_stack([training.loc[y.known, FEATURES], y.loc[y.known, "event"]])
    assert np.isfinite(raw).all() and (raw.std(axis=0) > 0).all()
    digest = hashlib.sha256(raw.astype("<f8").tobytes()).hexdigest()
    return training, target, y, raw, digest


def table(frame, name, write, directory=HERE):
    data = frame.to_csv(index=False, float_format="%.11g", lineterminator="\n").encode()
    path = directory / name
    if write:
        path.write_bytes(data)
    elif path.read_bytes() != data:
        raise ValueError(f"Cannot reproduce {name}")
