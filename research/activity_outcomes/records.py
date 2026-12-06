"""Read the versioned participant workbook and construct the study outcomes."""

import hashlib
import os
import tempfile
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

SOURCE = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0179867.s002"
SHA256 = "a0522186ddcc546cbb18c092939325162621858d554657641bda41a014f3d32c"
FILENAME = "activity-knee.xlsx"
FEATURES = ["cas", "nms", "age"]
GROUPED = False


def decode(path):
    d = pd.read_excel(path, engine="openpyxl", header=25)
    if (
        len(d) != 90
        or set(d.Group) != {1, 2}
        or set(d["Independent mobility"]) != {0, 1}
    ):
        raise ValueError("Unexpected hip fracture records")
    attained = d["Independent mobility"].eq(1)
    day = d["Day of independent mobility"]
    if not attained.equals(day.notna()):
        raise ValueError("Independence flag disagrees with timing")
    early = (day.le(7) & attained) | (
        d["CAS baseline"].eq(6) & d["Post oprerative day of inclusion"].le(7)
    )
    return pd.DataFrame(
        {
            "person": d.index.map(lambda n: f"workbook-row-{n + 27}"),
            "arm": d.Group - 1,
            "cas": d["CAS baseline"],
            "nms": d["NMS baseline"],
            "age": d.Age,
            "event": (~early).astype(int),
            "ever_independent": attained,
            "home": d["Discharge destination"].eq(1),
            "initially_dependent": d["CAS baseline"] < 6,
            "discharge_day": d["Post opr Day of discharge"],
            "followup_cas": d["CAS Total Follow up"],
            "destination": d["Discharge destination"],
        }
    )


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
        with urlopen(SOURCE, timeout=60) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != SHA256:
            raise ValueError("Publisher file has changed")
        with tempfile.NamedTemporaryFile(dir=cache, delete=False) as tmp:
            tmp.write(content)
        os.replace(tmp.name, path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Invalid cached workbook")
    data = decode(path)
    if data.person.duplicated().any() or data.person.isna().any():
        raise ValueError("Expected unique people")

    def key(value):
        return hashlib.sha256(
            ("activity-outcomes-v17/" + str(value)).encode()
        ).hexdigest()

    data["key"] = data.person.map(key)
    data = data.sort_values("key").reset_index(drop=True)
    if GROUPED:
        if data.block.isna().any():
            raise ValueError("Missing ID prefix")
        sizes = data.block.value_counts().to_dict()
        totals = [0, 0]
        fold = {}
        for block in sorted(sizes, key=lambda b: (-sizes[b], key(b))):
            half = int(totals[0] > totals[1])
            fold[block] = half
            totals[half] += sizes[block]
        data["fold"] = data.block.map(fold)
    else:
        data["fold"] = data.groupby("arm").cumcount() % 2
        data["block"] = data.key
    return data
