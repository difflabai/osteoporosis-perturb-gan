import pandas as pd


def read_source(path):
    fields = ["TUG baseline time (s)", "TUG time Follow-up (s)"]
    d = pd.read_excel(path, header=25, usecols=["Group", *fields])
    return d[fields].rename(columns=dict(zip(fields, ["earlier", "later"])))


def read_target(path, outcomes):
    fields = ["TUG_T2", "FAC_T2"] if outcomes else ["Intervention", "TUG_T1"]
    d = (
        pd.read_excel(path, usecols=["Participant code", *fields])
        .dropna(subset=["Participant code"])
        .set_index("Participant code")
    )
    if outcomes:
        return d.rename(columns={"TUG_T2": "later", "FAC_T2": "ambulation"})
    return d.rename(columns={"Intervention": "arm", "TUG_T1": "earlier"})
