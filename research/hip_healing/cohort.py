"""Extract only the designated study fields from the released trial workbook."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from openpyxl import load_workbook
from openpyxl.utils.cell import column_index_from_string

HERE = Path(__file__).resolve().parent
FILE = "41598_2025_3720_MOESM1_ESM.xlsx"
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC12134263.1/" + FILE
SHA = "0d0ce24b94609e723a39ed00a3cde1e13d2823aff9a9d102fae32199ef96cdd7"
ARMS = ("placebo", "teriparatide")
FEATURES = ["age", "preop_hhs"]


def source(cache):
    path = cache / FILE
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        response = requests.get(URL, timeout=40)
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest() != SHA:
            raise ValueError("Unexpected workbook download")
        path.write_bytes(response.content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected workbook")
    return path


def get_rows(cache):
    book = load_workbook(source(cache), data_only=True, read_only=True)
    try:
        rows = {arm: list(book[arm + " group"].values)[4:] for arm in ARMS}
    finally:
        book.close()
    control, active = [rows[arm] for arm in ARMS]
    assert len(control) == 29 and len(active) == 25
    assert all(row[1] == "a" for row in active)
    assert all(row[1] == "b" for row in control[:25])
    assert all(
        left[:16] == right[:16] for left, right in zip(control[25:], active[-4:])
    )
    ordered = control[:25] + active
    assert len({r[0] for r in ordered}) == 50
    return ordered


def baseline(rows):
    subjects = np.random.default_rng(12134264).permutation(np.arange(1, 51))
    data = pd.DataFrame(
        {
            "subject": subjects,
            "row": np.arange(50),
            "arm": np.repeat(ARMS, 25),
            "age": [float(row[4]) for row in rows],
            "preop_hhs": [float(row[15]) for row in rows],
        }
    )
    rng = np.random.default_rng(12134263)
    data["held"] = False
    for arm in ARMS:
        idx = data.index[data.arm == arm]
        data.loc[rng.choice(idx, 10, replace=False), "held"] = True
    assert data.preop_hhs.between(0, 100).all() and data.age.notna().all()
    return data.set_index("subject").sort_index()


def extract(rows, people, columns):
    indices = {name: column_index_from_string(col) - 1 for name, col in columns.items()}
    return people.assign(
        **{name: [rows[i][j] for i in people.row] for name, j in indices.items()}
    )


def training(cache):
    rows = get_rows(cache)
    data = extract(rows, baseline(rows).query("not held"), {"hhs12": "DU"})
    out = {}
    for arm in ARMS:
        group = data.query("arm == @arm").dropna(subset=["hhs12"])
        assert group.hhs12.between(0, 100).all()
        raw = group[FEATURES + ["hhs12"]].to_numpy(dtype="<f8")
        ids = group.index.to_numpy(dtype="<i8")
        digest = hashlib.sha256(
            SHA.encode() + ids.tobytes() + raw.tobytes()
        ).hexdigest()
        assert len(raw) >= 5 and (raw.std(axis=0) > 0).all()
        out[arm] = (raw, ids, digest)
    return out


def table(name, rows, write):
    content = pd.DataFrame(rows).to_csv(
        index=False, float_format="%.10g", lineterminator="\n"
    )
    path = HERE / name
    if write:
        path.write_text(content)
    elif path.read_text() != content:
        raise AssertionError(name)
