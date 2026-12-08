"""Harmonize the blinded pre-scan predictors in NHANES III and EPIDOS."""

import hashlib
import itertools
import os
import shutil
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
import xlrd

HERE = Path(__file__).resolve().parent
FEATURES = ["age_band", "bmi_band", "gait_band"]
GRID = pd.DataFrame(
    itertools.product(range(1, 5), range(1, 4), range(1, 5)), columns=FEATURES
)
CUT = 0.577
FILES = {
    "exam.dat": (
        "https://wwwn.cdc.gov/nchs/data/nhanes3/1a/exam.dat",
        "b2eba81d3c4f921a4fafe6847818e27813eab4a3494bcc26f90a6fe3fcc71fec",
    ),
    "epidos.xls": (
        "https://journals.plos.org/plosone/article/file?type=supplementary&id=info:doi/10.1371/journal.pone.0120125.s001",
        "029d616f3d8c18f5fdb4906230cfd913c9b60c841aedd6dde3457bb9458db106",
    ),
}


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def source(cache, name):
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / name
    url, sha = FILES[name]
    if not path.exists():
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            with urlopen(url, timeout=120) as stream, tmp.open("wb") as out:
                shutil.copyfileobj(stream, out)
            if digest(tmp) != sha:
                raise ValueError(f"Published file changed: {name}")
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    if digest(path) != sha:
        raise ValueError(f"Local file differs from release: {name}")
    return path


def us(cache, phase, outcomes=False):
    fields = {
        "id": (0, 5),
        "sex": (14, 15),
        "age": (15, 17),
        "unit": (17, 18),
        "phase": (39, 40),
        "bmi": (1523, 1527),
        "walk_a": (6214, 6218),
        "walk_b": (6220, 6224),
    }
    if outcomes:
        fields.update(scan=(5264, 5265), density=(5275, 5280))
    raw = pd.read_fwf(
        source(cache, "exam.dat"),
        names=list(fields),
        colspecs=list(fields.values()),
        na_values={
            "bmi": ["8888"],
            "walk_a": ["8888"],
            "walk_b": ["8888"],
            "density": ["88888"],
        },
    )
    r = raw.query("sex==2 and unit==2 and age>=75 and phase==@phase").set_index(
        "id", verify_integrity=True
    )
    times = r[["walk_a", "walk_b"]]
    assert r.bmi.dropna().between(7, 80).all() and times.stack().between(0.1, 60).all()
    speed = 2.4384 / times.mean(axis=1)
    d = pd.DataFrame(index=r.index)
    d["age_band"] = np.digitize(r.age, [80, 85, 90]) + 1
    d["bmi_band"] = np.where(r.bmi < 18.5, 1, np.where(r.bmi <= 30, 2, 3))
    d["gait_band"] = np.digitize(speed, [0.60, 0.85, 1]) + 1
    d["available"] = r.bmi.notna() & speed.notna()
    d["gait_measured"] = speed.notna()
    d["bmi_measured"] = r.bmi.notna()
    if outcomes:
        d["density"] = r.density.where(r.scan == 1)
        assert d.density.dropna().between(0.23, 1.85).all()
    return d.sort_index()


def french(cache, subset, outcomes=False):
    book = xlrd.open_workbook(str(source(cache, "epidos.xls")), on_demand=True)
    try:
        sheet = book.sheet_by_index(0)
        columns = sheet.row_values(0)
        mapping = {
            "IDENT": "id",
            "Age_cl": "age_band",
            "BMI_3cl": "bmi_band",
            "vit_marche_cl": "gait_band",
        }
        if outcomes:
            mapping.update(Fracture_col="fracture", DMO_Col="density_category")
        d = (
            pd.DataFrame(
                {v: sheet.col_values(columns.index(k), 1) for k, v in mapping.items()},
                dtype=int,
            )
            .set_index("id", verify_integrity=True)
            .sort_index()
        )
    finally:
        book.release_resources()
    held = np.array(
        [
            int.from_bytes(hashlib.sha256(f"epidos-v1/{i}".encode()).digest(), "big")
            % 3
            == 0
            for i in d.index
        ]
    )
    assert len(d) == 7547 and held.sum() == 2538
    if subset == "development":
        return d[~held]
    if subset == "evaluation":
        return d[held]
    if subset != "all":
        raise ValueError(subset)
    return d


def training(cache):
    d = us(cache, 1, True).query("available").dropna(subset=["density"])
    fr = french(cache, "development", True)
    groups = {
        "density": d[[*FEATURES, "density"]],
        "case": fr.loc[fr.fracture == 1, FEATURES],
        "noncase": fr.loc[fr.fracture == 0, FEATURES],
    }
    return {
        k: (
            v.to_numpy(float),
            v.index.to_numpy("int64"),
            hashlib.sha256(v.to_csv(float_format="%.12g").encode()).hexdigest(),
        )
        for k, v in groups.items()
    }


def store(df, name, write):
    payload = df.to_csv(index=False, float_format="%.12g", lineterminator="\n").encode()
    path = HERE / name
    if write:
        path.write_bytes(payload)
    elif path.read_bytes() != payload:
        raise ValueError(f"Cannot reproduce {name}")
