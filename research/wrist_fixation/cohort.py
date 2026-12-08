"""Read public WRIST activity-analysis records, preserving the patient-level split."""

import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0232684.s002"
SHA256 = "56ffe76957e77d24a371786e653ac43c66c28fafc9c8a2927ba97fd118416101"
ARMS = {1: "volar_plate", 2: "external_fixation", 3: "pinning"}
FEATURES = ["age", "active"]


def cohort(cache, subset, endpoints):
    if subset not in {"development", "reserved"}:
        raise ValueError(subset)
    path = cache / "s002"
    if not path.exists():
        with urlopen(URL, timeout=30) as response:
            payload = response.read()
        if hashlib.sha256(payload).hexdigest() != SHA256:
            raise ValueError("Unexpected WRIST participant file")
        cache.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
    payload = path.read_bytes()
    assert hashlib.sha256(payload).hexdigest() == SHA256
    rows = list(csv.DictReader(io.StringIO(payload.decode("utf-8"))))
    assert len(rows) == len({r["studyid"] for r in rows}) == 280
    records = []
    for arm in ARMS:
        group = sorted(
            (r for r in rows if int(r["randass"]) == arm),
            key=lambda r: hashlib.sha256(("wrist17/" + r["studyid"]).encode()).digest(),
        )
        assert len(group) == {1: 63, 2: 62, 3: 55}[arm]
        middle = len(group) // 2
        people = group[middle:] if subset == "development" else group[:middle]
        for person in people:
            record = {
                "studyid": int(person["studyid"]),
                "age": int(person["age"]),
                "active": {"active": 1, "sedentary": 0}[person["rapa"]],
                "arm": arm,
            }
            for name in endpoints:
                value = person[name].strip()
                record[name] = float(value) if value not in {"", "NA", "."} else np.nan
            records.append(record)
    return pd.DataFrame(records).sort_values("studyid").reset_index(drop=True)


def training(cache):
    df = cohort(cache, "development", ["6w_mhqfin"]).dropna()
    assert df["6w_mhqfin"].between(0, 100).all()
    result = {}
    for arm, group in df.groupby("arm"):
        ids = group.studyid.to_numpy(dtype="<i8")
        raw = group[FEATURES + ["6w_mhqfin"]].to_numpy(dtype="<f8")
        digest = hashlib.sha256(ids.tobytes() + raw.tobytes()).hexdigest()
        result[arm] = (raw, ids, digest)
    return result
