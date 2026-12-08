"""Read only the aggregate-free numerical columns needed from the trial archive."""

import hashlib
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyreadstat
import requests

HERE = Path(__file__).resolve().parent
URL = "https://data.mendeley.com/public-api/zip/dmd8t9kss4/download/1"
DIGEST = "c1690aa295870922f672320792f78c9d562e2071a63eae2179c0b31197bf3500"
ARMS = {1: "control", 2: "peng"}
FEATURES = ["Age", "VASBasal"]


def source(cache):
    cache.mkdir(exist_ok=True, parents=True)
    path = cache / "PENG data_1.sav"
    if not path.exists():
        response = requests.get(URL, timeout=45)
        response.raise_for_status()
        with ZipFile(BytesIO(response.content)) as z:
            payload = z.read("PENG data_1.sav")
        if hashlib.sha256(payload).hexdigest() != DIGEST:
            raise ValueError("Downloaded source changed")
        path.write_bytes(payload)
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Cached source changed")
    return path


def baseline(cache):
    d, meta = pyreadstat.read_sav(source(cache), usecols=["Group", *FEATURES])
    assert meta.variable_value_labels["Group"] == {1: "Control", 2: "PENG"}
    assert d.Group.value_counts().to_dict() == {1: 30, 2: 30}
    assert d.VASBasal.notna().all()
    d["person"] = np.random.default_rng(9275).permutation(np.arange(1, 61))
    d["row"] = d.index
    d["held"] = True
    rng = np.random.default_rng(9276)
    for arm in ARMS:
        d.loc[rng.permutation(d.index[d.Group == arm])[:15], "held"] = False
    return d.set_index("person").sort_index()


def outcomes(cache, d, cols):
    frames = []
    path = source(cache)
    for person, row in d.iterrows():
        df, _ = pyreadstat.read_sav(
            path, row_offset=int(row["row"]), row_limit=1, usecols=["Group", *cols]
        )
        assert df.Group.tolist() == [row.Group]
        df.index = [person]
        frames.append(df.drop(columns="Group"))
    return d.join(pd.concat(frames), validate="one_to_one")


def feature_values(rows, median):
    return rows[FEATURES].fillna({"Age": median}).to_numpy(float)


def training(cache):
    d = baseline(cache)
    result = {}
    for arm in ARMS:
        train = outcomes(cache, d[(~d.held) & (d.Group == arm)], ["PainPosit"])
        x = feature_values(train, train.Age.median())
        raw = np.column_stack([x, train.PainPosit])
        assert (
            np.isfinite(raw).all()
            and (raw.std(axis=0) > 0).all()
            and np.isin(raw[:, 2], [1, 2, 3, 4]).all()
        )
        ids = train.index.to_numpy(int)
        digest = hashlib.sha256(
            ids.astype("<i8").tobytes() + raw.astype("<f8").tobytes()
        ).hexdigest()
        result[arm] = (raw, ids, digest)
    return result


def table(name, d, write):
    path = HERE / name
    text = d.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        path.write_text(text)
    elif text != path.read_text():
        raise AssertionError(name)
