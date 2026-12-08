"""Read injury features without opening the held Brazilian outcome columns."""

import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
FILES = {
    "finland": (
        "0232153.s006",
        "a78d2d4d87700ad91fc6770527b63ff36f6a46cf38dea1b24046cb770becc673",
    ),
    "brazil": (
        "0252667.s003",
        "ed04ad3cfd7288dc9bd8c8fb8c6ad737840aad4623712e43e499227575017676",
    ),
}
FEATURES = ["age", "dorsal", "inclination", "variance"]


def workbook(cache, country):
    supplement, digest = FILES[country]
    path = cache / f"{country}.xlsx"
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        url = (
            "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone."
            + supplement
        )
        with urlopen(url, timeout=45) as response:
            payload = response.read()
        assert hashlib.sha256(payload).hexdigest() == digest
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            tmp.write_bytes(payload)
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    return path


def development(cache):
    mapping = dict(
        zip(["Age", "Angulation_pre", "Inclination_pre", "UV_pre"], FEATURES)
    )
    mapping.update(
        ID="id", Angulation__3m="final_dorsal", Operativetreatment="operation"
    )
    d = pd.read_excel(workbook(cache, "finland"), usecols=list(mapping)).rename(
        columns=mapping
    )
    assert len(d) == 105 and d.id.is_unique and d[FEATURES].notna().all().all()
    return d


def baseline(cache):
    mapping = dict(
        zip(["age", "PT before CR", "RI before CR", "UV before CR"], FEATURES)
    )
    mapping.update({"ID": "id", "group": "group", "trauma ": "mechanism"})
    d = (
        pd.read_excel(workbook(cache, "brazil"), usecols=list(mapping))
        .rename(columns=mapping)
        .dropna(subset=["id"])
    )
    d["dorsal"] = -d.dorsal
    d["id"] = d.id.astype(int)
    assert len(d) == 128 and d.id.is_unique and d[FEATURES].notna().all().all()
    assert d.group.value_counts().to_dict() == {1: 64, 2: 64}
    return d


def inputs(dev, cls):
    rows = dev.loc[dev.final_dorsal.notna() & dev.final_dorsal.gt(10).eq(bool(cls))]
    raw = rows[FEATURES].to_numpy(dtype=float)
    ids = rows.id.astype(str).to_numpy(dtype="U")
    digest = hashlib.sha256(ids.tobytes() + raw.astype("<f8").tobytes()).hexdigest()
    return raw, ids, digest


def table(frame, filename, write):
    path = HERE / filename
    content = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        path.write_text(content)
    else:
        assert path.read_text() == content, filename
