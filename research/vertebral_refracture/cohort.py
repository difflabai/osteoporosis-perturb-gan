"""Read baseline DXA profiles and the two complementary follow-up flags."""

import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://zenodo.org/api/records/4268684/files/BS%20Predictivity%20AI%20Plos%20One.xlsx/content"
SHA = "59dd636445d5935f8dcfa320bc26ebc311eb9accb0456e81a0fa196a5b61b8a4"
BMD = ["Age", "LBMD", "Neck_BMD", "FTot_BMD"]
BSI = ["LBSI", "Neck_BSI", "Ftot_BSI"]
SETS = {"bmd": BMD, "strain": BMD + BSI}
COLUMNS = [
    "menopause_age",
    "weight",
    "Age",
    "BMI",
    "LBMC",
    "LBMD",
    "LBSI",
    "Neck_BMC",
    "Neck_BMD",
    "Neck_BSI",
    "FTot_BMC",
    "FTot_BMD",
    "Ftot_BSI",
]
FLAGS = ["new_fracture_yes", "new_fracture_no"]


def cohort(cache, subset, outcomes=False):
    path = cache / "bone-strain.xlsx"
    if not path.exists():
        with urlopen(URL, timeout=30) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != SHA:
            raise ValueError("Published workbook changed")
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Cached workbook changed")
    d = pd.read_excel(
        path, sheet_name="Foglio1", usecols=COLUMNS + (FLAGS if outcomes else [])
    )
    assert len(d) == 174 and not d[COLUMNS].duplicated().any()
    assert np.isfinite(d[COLUMNS]).all().all()
    d.index = pd.Index(np.arange(1, len(d) + 1), name="record")
    ordered = sorted(
        d.index, key=lambda i: hashlib.sha256(f"refracture17/{i}".encode()).digest()
    )
    halves = {"reserved": ordered[:87], "development": ordered[87:]}
    d = d.loc[sorted(halves[subset])].copy()
    if outcomes:
        valid = d[FLAGS].isin([0, 1]).all(axis=1) & d[FLAGS].sum(axis=1).eq(1)
        d["event"] = d.new_fracture_yes.where(valid)
    return d


def training(cache):
    d = cohort(cache, "development", True).dropna(subset=["event"])
    ids = d.index.to_numpy(dtype="<i8")
    result = {}
    for group, features in SETS.items():
        raw = d[features + ["event"]].to_numpy(dtype="<f8")
        digest = hashlib.sha256(ids.tobytes() + raw.tobytes()).hexdigest()
        result[group] = (raw, ids, digest)
    return result


def table(df, name, write):
    result = df.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    path = HERE / name
    if write:
        path.write_text(result)
    elif path.read_text() != result:
        raise AssertionError(name)
