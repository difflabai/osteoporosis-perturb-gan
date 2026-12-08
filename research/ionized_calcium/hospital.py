"""Form time-matched routine panels and free-calcium assays in two clinical demos."""

import numpy as np
import pandas as pd
from inputs import FEATURES, source

# mg/dL to mmol/L using the standard atomic weight of calcium (40.078 g/mol).
MGDL_TO_MMOL = 10 / 40.078


def mimic(cache, outcomes=False):
    pts = pd.read_csv(
        source(cache, "patients.csv.gz"),
        usecols=["subject_id", "anchor_age", "anchor_year"],
    )
    f = pd.read_csv(
        source(cache, "labevents.csv.gz"),
        usecols=[
            "subject_id",
            "hadm_id",
            "specimen_id",
            "labevent_id",
            "itemid",
            "charttime",
            "valuenum",
            "valueuom",
        ],
    )
    f = (
        f[f.itemid.isin([50893, 50862, 50808])]
        .dropna(subset=["hadm_id", "valuenum", "charttime"])
        .merge(pts, on="subject_id", validate="many_to_one")
    )
    f["time"] = pd.to_datetime(f.charttime)
    f = f[(f.anchor_age + f.time.dt.year - f.anchor_year) >= 50].copy()
    f["minute"] = f.time.astype("datetime64[ns]").astype("int64") // 60_000_000_000
    f = f.rename(columns={"subject_id": "id", "hadm_id": "stay", "labevent_id": "row"})
    f = f[
        ((f.itemid == 50893) & (f.valueuom == "mg/dL"))
        | ((f.itemid == 50862) & (f.valueuom == "g/dL"))
        | ((f.itemid == 50808) & (f.valueuom == "mmol/L"))
    ].copy()
    f["name"] = f.itemid.map({50893: "total", 50862: "albumin", 50808: "ion"})
    keys = ["id", "stay", "specimen_id", "minute"]
    panels = (
        f[f.name != "ion"]
        .sort_values("row")
        .drop_duplicates([*keys, "name"], keep="last")
        .pivot(index=keys, columns="name", values="valuenum")
        .dropna()
        .reset_index()
    )
    ions = f[f.name == "ion"][["id", "stay", "minute", "row", "valuenum"]].rename(
        columns={"minute": "ion_minute", "valuenum": "ion"}
    )
    pairs = panels.merge(ions, on=["id", "stay"])
    pairs["gap"] = (pairs.minute - pairs.ion_minute).abs()
    pairs = (
        pairs[pairs.gap <= 60]
        .sort_values(["id", "minute", "gap", "ion_minute", "specimen_id", "row"])
        .drop_duplicates("id")
    )
    pairs["site"] = "BIDMC"
    d = converted(pairs, outcomes)
    d.attrs["routine_panels"] = panels.id.nunique()
    return d


def eicu(cache, outcomes=False):
    pts = pd.read_csv(
        source(cache, "eicu-patient.csv.gz"),
        usecols=[
            "patientunitstayid",
            "patienthealthsystemstayid",
            "age",
            "uniquepid",
            "hospitalid",
            "hospitaladmitoffset",
            "hospitaldischargeyear",
        ],
    )
    pts = pts[pd.to_numeric(pts.age.replace("> 89", "90"), errors="coerce") >= 50]
    f = pd.read_csv(source(cache, "eicu-lab.csv.gz"))
    f = (
        f[f.labname.isin(["calcium", "albumin", "ionized calcium"])]
        .dropna(subset=["labresult", "labresultoffset"])
        .merge(pts, on="patientunitstayid", validate="many_to_one")
    )
    system = f.labmeasurenamesystem.str.lower()
    interface = f.labmeasurenameinterface.str.lower().str.replace(
        "gm", "g", regex=False
    )
    f = f[
        (system == interface)
        & (
            system
            == f.labname.map(
                {"calcium": "mg/dl", "albumin": "g/dl", "ionized calcium": "mg/dl"}
            )
        )
    ].copy()
    f = f.rename(
        columns={
            "uniquepid": "id",
            "hospitalid": "site",
            "patientunitstayid": "stay",
            "labresultoffset": "minute",
            "labid": "row",
        }
    )
    f["name"] = f.labname.map(
        {"calcium": "total", "albumin": "albumin", "ionized calcium": "ion"}
    )
    f = f.sort_values(["labresultrevisedoffset", "row"]).drop_duplicates(
        ["stay", "minute", "name"], keep="last"
    )
    keys = [
        "id",
        "site",
        "stay",
        "patienthealthsystemstayid",
        "hospitaladmitoffset",
        "hospitaldischargeyear",
        "minute",
    ]
    panels = (
        f[f.name != "ion"]
        .pivot(index=keys, columns="name", values="labresult")
        .dropna()
        .reset_index()
    )
    ions = f[f.name == "ion"][["stay", "minute", "row", "labresult"]].rename(
        columns={"minute": "ion_minute", "labresult": "ion"}
    )
    pairs = panels.merge(ions, on="stay")
    pairs["gap"] = (pairs.minute - pairs.ion_minute).abs()
    pairs = pairs[pairs.gap <= 60].copy()
    pairs["admission_minute"] = pairs.minute - pairs.hospitaladmitoffset
    # Within a discharge year, deidentification obscures order across hospital visits.
    first = pairs[
        pairs.hospitaldischargeyear
        == pairs.groupby("id").hospitaldischargeyear.transform("min")
    ]
    first = first[
        first.groupby("id").patienthealthsystemstayid.transform("nunique") == 1
    ]
    first = (
        first.sort_values(
            ["id", "admission_minute", "gap", "ion_minute", "stay", "row"]
        )
        .drop_duplicates("id")
        .copy()
    )
    if outcomes:
        first["ion"] *= MGDL_TO_MMOL
    d = converted(first, outcomes)
    d.attrs["routine_panels"] = panels.id.nunique()
    return d


def converted(pairs, outcomes):
    cols = [*FEATURES, "gap", "site"]
    if outcomes:
        cols.append("ion")
    d = pairs.set_index("id", verify_integrity=True)[cols].sort_index().copy()
    d.total *= MGDL_TO_MMOL
    d.albumin *= 10
    assert np.isfinite(d[FEATURES]).all().all()
    return d
