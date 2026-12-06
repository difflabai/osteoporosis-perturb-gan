"""Walking independently on level ground at the end of six-week rehabilitation."""

import pandas as pd

URL = "https://ndownloader.figshare.com/files/7276397"
SHA256 = "fe76935751c75476c68cb4de19d866a5c33c3aec934839a1943c017f08ecf334"
FILENAME = "hip.xlsx"
CONTROL = "Usual physical therapy"


def load(path):
    cols = [
        "Participant code",
        "Intervention",
        "FAC_T0",
        "FAC_T1",
        "FAC_T2",
        "Fallers",
        "Nr of falls",
        "Follow-up time in yrs",
    ]
    rows = pd.read_excel(path, usecols=cols, engine="openpyxl")
    data = rows.loc[rows["Participant code"].notna()].set_index("Participant code")
    if set(data.Intervention) != {
        CONTROL,
        "Adaptability treadmill",
        "Conventional treadmill",
    }:
        raise ValueError("Unexpected treatment labels")
    for field in ["FAC_T0", "FAC_T1", "FAC_T2"]:
        data[field] = pd.to_numeric(data[field], errors="raise")
        if not data[field].dropna().isin(range(6)).all():
            raise ValueError("Unexpected ambulation category")
    return data.assign(
        arm=data.Intervention, baseline=data.FAC_T0, margin=data.FAC_T1 - 3.5
    )


def additional_outcomes(data):
    out = {}
    for arm, frame in data.groupby("arm"):
        dependent = frame.loc[frame.baseline < 4]
        falls = frame[["Nr of falls", "Follow-up time in yrs", "Fallers"]].dropna()
        fall_count = int(falls["Nr of falls"].sum())
        years = float(falls["Follow-up time in yrs"].sum())
        out[arm] = {
            "fall_records": len(falls),
            "fallers": int(falls.Fallers.eq("Faller").sum()),
            "falls": fall_count,
            "person_years": years,
            "falls_per_person_year": fall_count / years,
            "initially_dependent": len(dependent),
            "dependent_reassessed": int(dependent.FAC_T1.notna().sum()),
            "dependent_reached_independence": int(dependent.FAC_T1.ge(4).sum()),
            "later_measured": int(frame.FAC_T2.notna().sum()),
            "later_independent": int(frame.FAC_T2.ge(4).sum()),
        }
    return out
