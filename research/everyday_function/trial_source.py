"""Read the public trial file and preserve one record per participant."""

import hashlib
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

import pandas as pd

URL = "https://ndownloader.figshare.com/files/7276397"
FILENAME = "hip.xlsx"
SHA256 = "fe76935751c75476c68cb4de19d866a5c33c3aec934839a1943c017f08ecf334"
LOW = 0
HIGH = 66
ACTIVE = "adaptability treadmill"
CONTROL = "conventional treadmill"
PRIMARY_UNIT = "NEADL points at ten weeks"
SECONDARY_UNIT = "NEADL points at twelve months"

RANDOMIZED = {ACTIVE: 24, CONTROL: 23, "usual physical therapy": 23}


def participants():
    cache = Path(
        os.environ.get(
            "PARTICIPANT_SOURCE_CACHE",
            Path.home() / ".cache/difflab-participant-outcomes",
        )
    )
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / FILENAME
    if not path.exists():
        with urlopen(
            Request(URL, headers={"User-Agent": "study-reproduction"}), timeout=45
        ) as resp:
            raw = resp.read()
        if hashlib.sha256(raw).hexdigest() != SHA256:
            raise ValueError("Unexpected downloaded trial file")
        with NamedTemporaryFile(dir=cache, delete=False) as tmp:
            tmp.write(raw)
        os.replace(tmp.name, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Trial file checksum mismatch")
    data = read_trial(path)
    if data.index.has_duplicates or data.index.hasnans or data.arm.isna().any():
        raise ValueError("Missing or duplicate participant or group")
    for field in data.columns.drop("arm"):
        data[field] = pd.to_numeric(data[field], errors="raise")
    for field in ["baseline", "outcome"]:
        if not data[field].dropna().between(LOW, HIGH).all():
            raise ValueError(f"{field} outside rating scale")
    data["key"] = [
        hashlib.sha256(f"everyday-function-v17/{i}".encode()).hexdigest()
        for i in data.index
    ]
    data = data.sort_values("key")
    data["fold"] = data.groupby("arm").cumcount() % 2
    return data


def read_trial(path):
    data = pd.read_excel(path)
    data = data.loc[data["Participant code"].notna()].set_index("Participant code")
    arms = data.Intervention.map(
        {
            "Adaptability treadmill": ACTIVE,
            "Conventional treadmill": CONTROL,
            "Usual physical therapy": "usual physical therapy",
        }
    )
    values = data[["NEADL_T0", "NEADL_T2", "NEADL_T3"]].apply(
        pd.to_numeric, errors="raise"
    )
    return pd.DataFrame(
        {
            "arm": arms,
            "baseline": values.NEADL_T0,
            "outcome": values.NEADL_T2,
            "secondary": values.NEADL_T3,
        }
    )
