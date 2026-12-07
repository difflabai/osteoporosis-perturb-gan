"""Reconstruct the randomized cohort and the training-only fall histograms."""

import argparse
import hashlib
import json
from collections import Counter
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
URL = "https://ndownloader.figshare.com/files/7276397"
DIGEST = "fe76935751c75476c68cb4de19d866a5c33c3aec934839a1943c017f08ecf334"
ARMS = {
    "Conventional treadmill": "conventional",
    "Adaptability treadmill": "adaptability",
    "Usual physical therapy": "usual",
}


def archive(path, value, write):
    content = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError(f"{path.name} differs from the archive")


def extract(payload):
    from openpyxl import load_workbook

    if hashlib.sha256(payload).hexdigest() != DIGEST:
        raise ValueError("The source differs from the authors' workbook")
    sheet = load_workbook(BytesIO(payload), read_only=True, data_only=True).worksheets[
        0
    ]
    rows = iter(sheet.values)
    header = next(rows)
    records = [
        dict(zip(header, row, strict=True)) for row in rows if row[0] is not None
    ]
    if len(records) != 70 or len({p["Participant code"] for p in records}) != 70:
        raise ValueError("Expected 70 unique randomized participants")
    people = []
    for p in records:
        arm = ARMS[p["Intervention"]]
        fac = p["FAC_T1"]
        clearance = p["Obstacle success rate_T1 (%)"]
        falls, years = p["Nr of falls"], p["Follow-up time in yrs"]
        if fac is not None and (type(fac) is not int or not 0 <= fac <= 5):
            raise ValueError("Unexpected walking category")
        if clearance is not None and not 0 <= clearance <= 100:
            raise ValueError("Unexpected obstacle score")
        if (falls is None) != (years is None):
            raise ValueError("Partial calendar record")
        if falls is not None and (
            type(falls) is not int
            or falls < 0
            or not 0.5 <= years <= 1
            or (falls > 0) != (p["Fallers"] == "Faller")
        ):
            raise ValueError("Inconsistent fall calendar")
        people.append(
            {
                "arm": arm,
                "clearance": clearance,
                "independent": None if fac is None else fac >= 4,
                "falls": falls,
                "years": years,
            }
        )
    return people


def training(people, held):
    hist = [Counter(), Counter()]
    for p in people:
        if p["arm"] != held and p["clearance"] is not None and p["falls"] is not None:
            hist[int(p["clearance"] == 100)][p["falls"]] += 1
    return {
        "held_arm": held,
        "fall_counts_missed_then_perfect": [sorted(map(list, h.items())) for h in hist],
    }


def load(workbook=None):
    if workbook:
        return extract(workbook.read_bytes())
    with urlopen(URL, timeout=30) as response:
        return extract(response.read())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    people = load(args.workbook)
    for held in ARMS.values():
        archive(ROOT / "training" / f"{held}.json", training(people, held), args.write)
