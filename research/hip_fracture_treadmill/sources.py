"""Extract the publicly shared hip-fracture trial workbook and create enrollment folds."""

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
URL = "https://ndownloader.figshare.com/files/7276397"
SHA256 = "fe76935751c75476c68cb4de19d866a5c33c3aec934839a1943c017f08ecf334"
ARMS = ("conventional", "adaptability", "usual")
FEATURES = ["poma0", "fac0", "long_walk", "tmt_complete"]


def table(frame, name, write):
    target = HERE / name
    data = frame.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    if write:
        target.write_text(data)
    elif target.read_text() != data:
        raise ValueError(f"Replay mismatch for {name}")


def extract(path, write):
    if not path.exists():
        with urlopen(URL, timeout=50) as r:
            payload = r.read()
        assert hashlib.sha256(payload).hexdigest() == SHA256
        path.write_bytes(payload)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA256
    raw = pd.read_excel(path, sheet_name="Sheet1", engine="openpyxl")
    raw = raw[raw.Intervention.notna()].copy()
    arm = raw.Intervention.map(
        {
            "Conventional treadmill": "conventional",
            "Adaptability treadmill": "adaptability",
            "Usual physical therapy": "usual",
        }
    )
    seq = raw["Participant code"].str.extract(r"^PP(\d+)-")[0].astype(int)
    assert set(seq) == set(range(1, 71)) and arm.value_counts().to_dict() == {
        "adaptability": 24,
        "conventional": 23,
        "usual": 23,
    }
    df = pd.DataFrame(
        {
            "person": seq,
            "arm": arm,
            "group6": (seq - 1) // 6,
            "fold": ((seq - 1) // 6) % 3,
        }
    )
    for name in ["POMA", "FAC", "EMS", "NEADL", "FESI"]:
        for t in [0, 1, 2, 3]:
            col = f"{name}_T{t}"
            if col in raw:
                df[f"{name.lower()}{t}"] = pd.to_numeric(raw[col])
    for visit in [1, 2]:
        measures = {
            "obstacle_success": f"Obstacle success rate_T{visit} (%)",
            "obstacle_speed": f"10MWT_obstacle T{visit} (km/h)",
            "cognitive_speed": f"10MWT_cognitive T{visit} (km/h)",
            "ordinary_speed": f"10MWT_T{visit} (km/h)",
            "subtractions_walking": f"Number of succesful subtractions during walking_T{visit} (scaled to 60 s)",
        }
        for name, column in measures.items():
            df[f"{name}{visit}"] = pd.to_numeric(raw[column])
    df["long_walk"] = raw["Pre-fracture tolerated walking distance (m)"].map(
        {"<1000": 0, ">1000": 1}
    )
    df["tmt_complete"] = raw["Completed TMTb within 5 min"].map(
        {"Completed within 5 min": 1, "Not completed within 5 min": 0}
    )
    df["falls"] = pd.to_numeric(raw["Nr of falls"])
    df["years"] = pd.to_numeric(raw["Follow-up time in yrs"])
    df["faller_code"] = raw.Fallers.map({"Faller": 1, "non-faller": 0})
    df["documented"] = df.fac2.ge(4).astype(int)
    for t in [0, 1, 2, 3]:
        assert (
            df[f"fac{t}"].dropna().isin(range(6)).all()
            and df[f"poma{t}"].dropna().between(0, 28).all()
        )
    assert df.long_walk.notna().all() and df.tmt_complete.isna().sum() == 1
    assert df.person.is_unique
    df = df.sort_values("person")
    table(df, "participants.csv", write)
    for fold in range(3):
        train = df[df.fold != fold]
        test = df[df.fold == fold]
        table(
            train[["person", "fold", "arm", *FEATURES, "documented"]],
            f"train_{fold}.csv",
            write,
        )
        table(test[["person", "fold", *FEATURES]], f"input_{fold}.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("workbook", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    extract(a.workbook, a.write)
