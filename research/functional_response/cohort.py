"""Walking independently on level ground at the end of six-week rehabilitation."""

import pandas as pd

URL = "https://ndownloader.figshare.com/files/7276397"
SHA256 = "fe76935751c75476c68cb4de19d866a5c33c3aec934839a1943c017f08ecf334"
FILENAME = "hip.xlsx"
CONTROL = "Usual physical therapy"


def load(path):
    cols = ["Participant code", "Intervention", "FAC_T0", "FAC_T1", "FAC_T2", "Fallers"]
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
