"""Extract anonymous walking-score counts from the trial's public supplement."""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
ARMS = {
    "Adaptability treadmill": "adaptability",
    "Conventional treadmill": "conventional",
    "Usual physical therapy": "usual",
}
SHA256 = "fe76935751c75476c68cb4de19d866a5c33c3aec934839a1943c017f08ecf334"


def store(path, value, write):
    serialized = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(serialized)
    elif path.read_text() != serialized:
        raise ValueError(f"Different from archive: {path.name}")


def extract(payload):
    from io import BytesIO

    import openpyxl

    if hashlib.sha256(payload).hexdigest() != SHA256:
        raise ValueError("Original workbook digest changed")
    rows = iter(
        openpyxl.load_workbook(BytesIO(payload), read_only=True, data_only=True)
        .worksheets[0]
        .values
    )
    header = next(rows)
    patients = [
        dict(zip(header, row, strict=True)) for row in rows if row[0] is not None
    ]
    if (
        len({p["Participant code"] for p in patients}) != len(patients)
        or len(patients) != 70
    ):
        raise ValueError("Randomized participant IDs differ")
    transitions = Counter()
    falls = {
        arm: {"observed": 0, "fallers": 0, "events": 0, "person_years": 0.0}
        for arm in ARMS.values()
    }
    for patient in patients:
        arm = ARMS[patient["Intervention"]]
        scores = tuple(patient[f"FAC_T{t}"] for t in range(4))
        if any(
            v is not None and (type(v) is not int or not 0 <= v <= 5) for v in scores
        ):
            raise ValueError("Invalid walking category")
        transitions[arm, *scores] += 1
        n, time = patient["Nr of falls"], patient["Follow-up time in yrs"]
        if n is None and time is None:
            continue
        if (
            type(n) is not int
            or n < 0
            or not time
            or time <= 0
            or (n > 0) != (patient["Fallers"] == "Faller")
        ):
            raise ValueError("Inconsistent falls calendar")
        f = falls[arm]
        f["observed"] += 1
        f["fallers"] += n > 0
        f["events"] += n
        f["person_years"] += time
    for f in falls.values():
        f["person_years"] = round(f["person_years"], 4)
    return {"patterns": [[*key, n] for key, n in transitions.items()], "falls": falls}


def counts(patterns, held_arm):
    # Dimensions are six-week status (independent, dependent) and the later FAC 0–5.
    hist = [[0] * 6 for _ in range(2)]
    for arm, _, t1, t2, _, n in patterns:
        if arm != held_arm and t1 is not None and t2 is not None:
            hist[int(t1 < 4)][t2] += n
    return hist


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.workbook:
        payload = args.workbook.read_bytes()
    else:
        with urlopen(
            "https://ndownloader.figshare.com/files/7276397", timeout=30
        ) as response:
            payload = response.read()
    observed = extract(payload)
    store(ROOT / "observed.json", observed, args.write)
    for arm in ARMS.values():
        store(
            ROOT / "training" / f"{arm}.json",
            counts(observed["patterns"], arm),
            args.write,
        )
