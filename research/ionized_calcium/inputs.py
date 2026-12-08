"""Read the published survey fields and verify all source bytes."""

import hashlib
import os
import sys
from functools import partial
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / "first_fracture_review"))
from cohort import table

save = partial(table, directory=HERE)
FEATURES = ["total", "albumin"]
CDC = "https://wwwn.cdc.gov/nchs/data/nhanes3/1a/"
MIMIC = "https://physionet.org/files/mimic-iv-demo/2.2/hosp/"
EICU = "https://physionet.org/files/eicu-crd-demo/2.0.1/"
FILES = {
    "labse.dat": (
        "https://wwwn.cdc.gov/nchs/data/nhanes3/3a/labse.dat",
        "29f9fc2c63d3191fae86dea8429092cf202a9cf60ba7046b9513440f8841c2fe",
    ),
    "lab.dat": (
        CDC + "lab.dat",
        "b87ae166c02e4907b08b7a52a1c01122b4173ec2970b891b624f43cedc038e48",
    ),
    "labevents.csv.gz": (
        MIMIC + "labevents.csv.gz",
        "d51a4cf1ea63245abe7d544b0d50a928e9ee2ec5eb9a5ce85500aed0bd6c6dfc",
    ),
    "patients.csv.gz": (
        MIMIC + "patients.csv.gz",
        "59dcc6cd8450ddf03ad32cc7d76e41caa4c9633541715987f590c74835cf6fae",
    ),
    "eicu-lab.csv.gz": (
        EICU + "lab.csv.gz",
        "e06852850abeb65211bc22ac43f17121ba41b14656fac862396449af84d8273a",
    ),
    "eicu-patient.csv.gz": (
        EICU + "patient.csv.gz",
        "15e1eb52169828e3cfff3b67132a087298de4d0365bbb31bb294f6043bffd474",
    ),
}


def source(cache, name):
    url, digest = FILES[name]
    path = cache / name
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with urlopen(url, timeout=90) as response:
            payload = response.read()
        if hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError(f"Changed download: {name}")
        temporary = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            temporary.write_bytes(payload)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Changed source file: {name}")
    return path


def survey(cache, phase, outcomes=False):
    names = ["id", "age", "unit", "phase", "ion", "total", "albumin"]
    bounds = [
        (0, 5),
        (15, 17),
        (17, 18),
        (39, 40),
        (1514, 1518),
        (1734, 1739),
        (1848, 1851),
    ]
    df = pd.read_fwf(
        source(cache, "lab.dat"),
        colspecs=bounds,
        names=names,
        na_values={"albumin": ["888"], "total": ["88888"], "ion": ["8888"]},
    )
    eligible = df.loc[(df.phase == phase) & (df.unit == 2) & (df.age >= 50)]
    d = (
        eligible.dropna(subset=["total", "albumin", "ion"])
        .set_index("id", verify_integrity=True)
        .sort_index()
    )
    assert d.total.between(1.65, 3.85).all() and d.albumin.between(9, 61).all()
    d.attrs["routine_panels"] = len(eligible.dropna(subset=FEATURES))
    return d[[*FEATURES, "ion"] if outcomes else FEATURES].copy()


def training(cache):
    t = survey(cache, 1, True)
    raw = t[[*FEATURES, "ion"]].to_numpy(np.float64)
    digest = hashlib.sha256(t.to_csv(float_format="%.12g").encode()).hexdigest()
    return raw, t.index.to_numpy(), digest
