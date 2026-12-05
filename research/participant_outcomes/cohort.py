"""Published matched primary-prevention cohort and three-year risk pseudo-observations."""

import numpy as np
import pyreadstat

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC4393307.1/pone.0118178.s001.dta"
SHA256 = "b67b985f52f12403ad659b3fc217edc759ba5a1c5e1e6c4f706c5fdbc437eb60"
FILENAME = "fractures.dta"
FEATURES = ["Age", "BMI"]
EXTRA = [
    "DG93",
    "DG97",
    "DG131",
    "PROTONS",
    "CORTIS",
    "ANTIDEP",
    "BENZO",
    "OPIACIOS",
    "DG47",
    "DG59",
    "DG67",
    "DG70",
    "DG94",
    "DG105",
    "DG130",
]
HORIZON = 365.25 * 3


def read_participants(path):
    df, _ = pyreadstat.read_dta(
        path, usecols=["id", "group", "time", "fracture"] + FEATURES + EXTRA
    )
    if set(df.group) != {1, 3} or set(df.fracture) != {0, 1} or not (df.time > 0).all():
        raise ValueError("unexpected exposure, fracture or follow-up coding")
    return df.assign(arm=df.group.eq(3).astype(int)).set_index("id")


def risk_sets(time, event, horizon):
    stop, deaths = np.unique(time[event & (time <= horizon)], return_counts=True)
    exposed = time[:, None] >= stop
    return stop, deaths, exposed


def training_outcome(frame):
    time = frame.time.to_numpy()
    event = frame.fracture.to_numpy(dtype=bool)
    stop, deaths, exposed = risk_sets(time, event, HORIZON)
    risk = exposed.sum(axis=0)
    n = len(frame)
    full = 1 - np.prod(1 - deaths / risk)
    removed = event[:, None] & (time[:, None] == stop)
    rem_risk = risk - exposed
    rate = np.divide(
        deaths - removed,
        rem_risk,
        out=np.zeros_like(exposed, dtype=float),
        where=rem_risk > 0,
    )
    leave_one_out = 1 - np.prod(1 - rate, axis=1)
    return n * full - (n - 1) * leave_one_out
