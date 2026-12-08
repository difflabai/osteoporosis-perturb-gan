"""Reconstruct the treatment decision at discharge and dated hospital follow-up."""

import hashlib
import os
from functools import lru_cache
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
FILES = {
    "Clinical Variables Table.xlsx": (
        60700378,
        "64054343d6a2982151fa41b0eb4b615d9b0e8bc2c5844c6d8ec62d86401ba33b",
    ),
    "Variable Definition Table.xlsx": (
        60700360,
        "7b76bada87051a8163a1e8c68765d141da64096ad7769988b772a255dc5a79dd",
    ),
}
FEATURES = ["Age", "Gender", "CCI", "stay", "BMD"]
BINARY = [1, 4]
SPLIT = pd.Timestamp("2021-01-01")
FRACTURE_END = pd.Timestamp("2024-03-24")
DEATH_END = pd.Timestamp("2024-04-24")
DRUG_DATES = ["RYQzoltime", "RYQALNtime", "RYQDenosumab time"]
EPISODES = [f"Refracture{i}Date" for i in range(1, 6)]


def source(cache):
    cache.mkdir(exist_ok=True, parents=True)
    for name, (key, digest) in FILES.items():
        p = cache / name
        if not p.exists():
            tmp = p.with_suffix(f".{os.getpid()}.tmp")
            try:
                with urlopen(
                    f"https://ndownloader.figshare.com/files/{key}", timeout=60
                ) as r:
                    tmp.write_bytes(r.read())
                assert hashlib.sha256(tmp.read_bytes()).hexdigest() == digest
                tmp.replace(p)
            finally:
                tmp.unlink(missing_ok=True)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest
    return cache / "Clinical Variables Table.xlsx"


def study_key(value):
    return hashlib.sha256(f"kunshan-hip-review-{value}".encode()).hexdigest()[:20]


@lru_cache(maxsize=2)
def admission(cache):
    fields = [
        "ID",
        "globalindex",
        "ICD",
        "Admissiondate",
        "DischargeDate",
        "Deathtime",
        "Death_all",
        "ZOL",
        "ALN",
        *DRUG_DATES,
        "RYQzol",
        "RYQALN",
        "RYQDenosumab",
        "FLS",
        *[name for name in FEATURES if name != "stay"],
    ]
    d = pd.read_excel(source(cache), usecols=fields)
    d["source_row"] = d.index
    assert len(d) == 4782 and d.ID.is_unique and d.ID.notna().all()
    for c in ["Admissiondate", "DischargeDate", "Deathtime", *DRUG_DATES]:
        d[c] = pd.to_datetime(d[c], errors="coerce")
    d["key"] = d.ID.map(study_key)
    assert d.key.is_unique
    d["person"] = d.globalindex.fillna(d.ID.map(lambda i: f"distinct:{i}"))
    d["earliest"] = ~d.sort_values(["Admissiondate", "source_row"]).duplicated(
        "person"
    ).reindex(d.index)
    d["hip"] = d.Age.ge(65) & d.ICD.astype(str).str.match(r"^S72\.[012]")
    d["stay"] = (d.DischargeDate - d.Admissiondate).dt.days
    d["alive_discharge"] = ~(d.Death_all.eq(1) & d.Deathtime.le(d.DischargeDate))
    d["eligible"] = d.earliest & d.hip & d.stay.ge(0) & d.alive_discharge
    d["year"] = d.DischargeDate.dt.year
    d["boxes"] = d.ZOL.gt(0) | d.ALN.gt(0)
    d["dated"] = d[DRUG_DATES].le(d.DischargeDate, axis=0).any(axis=1)
    d["documented"] = d.boxes | d.dated
    d["pool"] = d.eligible & d[["ALN", "ZOL"]].notna().all(axis=1) & ~d.documented
    d["held"] = d.DischargeDate.ge(SPLIT)
    return d.drop(columns=["Deathtime", "Death_all"])


def outcomes(cache, d):
    index = frozenset(d.source_row)
    cols = [
        "ID",
        "Refracture",
        *EPISODES,
        "Refracturetime",
        "Deathtime",
        "Death_all",
        "Survivaltime",
    ]
    y = pd.read_excel(
        source(cache), usecols=cols, skiprows=lambda i: i > 0 and i - 1 not in index
    )
    g = d.merge(y, on="ID", validate="one_to_one").copy()
    assert len(g) == len(d)
    for c in [*EPISODES, "Deathtime"]:
        g[c] = pd.to_datetime(g[c], errors="coerce")
    dates = g[EPISODES]
    measured = dates.gt(g.DischargeDate, axis=0) & dates.le(FRACTURE_END)
    # Zero-flag records hold the end of follow-up in the first date field.
    measured &= ~(dates.eq(FRACTURE_END) & g.Refracture.eq(0).to_numpy()[:, None])
    g["first"] = dates.where(measured).min(axis=1)
    g["death"] = g.Deathtime.where(g.Death_all.eq(1))
    g["after_death"] = g["first"].gt(g.death)
    g["unresolved"] = (
        g.Refracture.gt(0)
        & g["first"].isna()
        & ~dates.le(g.DischargeDate, axis=0).any(axis=1)
    ) | g.after_death
    timed = g["first"].mask(g.after_death)
    g["event_days"] = (timed - g.DischargeDate).dt.days
    g["death_days"] = (g.death - g.DischargeDate).dt.days
    # The first-event time also serves as censoring time when there was no event.
    frac_end = (g.DischargeDate + pd.to_timedelta(g.Refracturetime, unit="D")).where(
        g.Refracture.eq(0)
    )
    vital_end = g.DischargeDate + pd.to_timedelta(g.Survivaltime, unit="D")
    end = pd.concat(
        [pd.Series(FRACTURE_END, index=g.index), vital_end, frac_end], axis=1
    ).min(axis=1)
    g["coverage_days"] = (end - g.DischargeDate).dt.days
    for horizon in [180, 365]:
        case = g.event_days.between(1, horizon)
        died = (
            ~case & g.death_days.between(1, horizon) & g.death_days.le(g.coverage_days)
        )
        unknown = ~case & ~died & (g.coverage_days.lt(horizon) | g.unresolved)
        g[f"event{horizon}"] = case.astype(int)
        g[f"died{horizon}"] = died.astype(int)
        g[f"unknown{horizon}"] = unknown.astype(int)
    return g


def training(cache):
    d = admission(cache)
    pre = d.pool & (d.DischargeDate + pd.Timedelta(days=180)).lt(SPLIT)
    return outcomes(cache, d[pre]).sort_values("key")


def inputs(g):
    raw = g[FEATURES].fillna(g[FEATURES].median()).to_numpy(dtype="<f8")
    raw = np.column_stack([raw, g.event180])
    ids = np.array([int(k[:15], 16) for k in g.key], dtype="<i8")
    assert len(set(ids)) == len(g) and np.isfinite(raw).all() and np.all(raw.std(0) > 0)
    return raw, ids, hashlib.sha256(ids.tobytes() + raw.tobytes()).hexdigest()


def save(frame, name, write):
    p = HERE / (name + ".csv")
    s = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        p.write_text(s)
    else:
        assert p.read_text() == s, name
