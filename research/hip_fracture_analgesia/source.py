"""Read the published, deidentified S1 workbook and extract the study variables."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0275793.s002"
SHA = "b6c94f73154202850197e57a2df31ea2eea72a46efd7c0ff79ecb888985ecfc3"


def record(filename, value, write):
    path = ROOT / filename
    if write:
        path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    elif json.loads(path.read_text()) != value:
        raise ValueError(f"Replay differs in {filename}")


def extract(data):
    from openpyxl import load_workbook

    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Unexpected S1 workbook")
    wb = load_workbook(BytesIO(data), data_only=True, read_only=True)
    headers, *rows = wb["Sheet1"].values
    out = []
    for i, row in enumerate(rows, 2):
        raw = dict(zip(headers, row, strict=True))
        arm = {"FICB Group": "FICB", "PENG Group": "PENG"}[raw["组别"]]
        pain = [raw[f"T{t} VAS at exercise"] for t in range(6)]
        motor = raw["Quadriceps motor block"]
        if not all(isinstance(p, int) and 0 <= p <= 10 for p in pain) or motor not in (
            0,
            1,
            2,
        ):
            raise ValueError(f"Unexpected outcome on source row {i}")
        out.append(
            {
                "row": i,
                "age_in_reported_range": 65 <= raw["Age(year)"] <= 85,
                "arm": arm,
                "movement_pain": pain,
                "motor_grade": motor,
                "fentanyl_0_24_ug": raw[
                    "Cumulative dose of postoperative fentanyl [μg]24 h postoperatively"
                ],
                "fentanyl_24_48_ug": raw[
                    "Cumulative dose of postoperative fentanyl [μg]24 -48 h postoperatively"
                ],
            }
        )
    for arm in ("FICB", "PENG"):
        members = sorted(
            (p for p in out if p["arm"] == arm),
            key=lambda p: hashlib.sha256(
                f"hip-analgesia-v1/{p['row']}".encode()
            ).digest(),
        )
        if len(members) != 25:
            raise ValueError("Incomplete trial arm")
        for j, p in enumerate(members):
            p["fold"] = j % 5
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--xlsx", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    if a.xlsx:
        data = a.xlsx.read_bytes()
    else:
        with urlopen(URL, timeout=30) as response:
            data = response.read()
    record("participants.json", extract(data), a.write)
