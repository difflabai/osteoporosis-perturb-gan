"""Project the source workbook to baseline fields or outcomes for selected people."""

import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SHA = "65c9a9fbe051f9308e88d0ce8b0c7937144ad07edde2dc0fe0dfac4c741c94b8"
URL = "https://ndownloader.figshare.com/files/48018715"
MONTH = 365.25 / 12
FEATURES = ["age", "female", "bmd", "prior"]
ADJUST = [*FEATURES, "albumin", "diabetes"]
PROP = [*ADJUST, "dialysis_months"]
BASE = {
    "ID": "id",
    "pralia": "ever",
    "baseline": "entry_date",
    "HDinitial": "hd_date",
    "pralia_firsttime": "dose_date",
    "age": "age",
    "female": "female",
    "baseDEXA": "bmd",
    "pastfracture": "prior",
    "Alb": "albumin",
    "DM": "diabetes",
}
END = {
    "endpoint": "end_date",
    "fractureonset": "incident_flag",
    "fracturetime": "fx_month",
    "death": "death_flag",
    "deathtime": "death_month",
    "fracture": "any_fracture",
}


def source(cache):
    path = cache / "dialysis.xlsx"
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(f".{os.getpid()}.tmp")
        try:
            with urlopen(URL, timeout=60) as response:
                tmp.write_bytes(response.read())
            assert hashlib.sha256(tmp.read_bytes()).hexdigest() == SHA
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    return path


def baseline(cache):
    d = pd.read_excel(source(cache), usecols=list(BASE)).rename(columns=BASE)
    assert len(d) == 214 and d.id.is_unique and d.ever.sum() == 52
    assert d.dose_date.notna().eq(d.ever.eq(1)).all()
    d["start"] = (d.dose_date - d.entry_date).dt.days.div(MONTH).fillna(np.inf)
    d["dialysis"] = (d.hd_date - d.entry_date).dt.days / MONTH
    d["person"] = [
        hashlib.sha256(f"dialysis-v17-{i}".encode()).hexdigest() for i in d.id
    ]
    d["dev"] = False
    for _, g in d.groupby("ever"):
        d.loc[g.sort_values("person").index[::2], "dev"] = True
    return d.drop(columns=["hd_date", "dose_date"])


def records(cache, scope):
    d = baseline(cache)
    if scope != "all":
        d = d.loc[d.dev.eq(scope == "development")]
    keep = frozenset(d.index)
    outcomes = pd.read_excel(
        source(cache),
        usecols=["ID", *END],
        skiprows=lambda i: i > 0 and i - 1 not in keep,
    ).rename(columns={"ID": "id", **END})
    d = d.merge(outcomes, on="id", validate="one_to_one")
    d["end"] = (d.end_date - d.entry_date).dt.days / MONTH
    d["death"] = d.end.where(d.death_flag.eq(1), np.inf)
    valid = d.incident_flag.eq(1) & d.fx_month.ge(0) & d.fx_month.le(d.end + 1)
    d["fracture"] = np.minimum(d.fx_month, d.end).where(valid, np.inf)
    return d.drop(columns=["end_date", "entry_date"])


def landmark(d, month=6):
    g = d.loc[(d.dialysis <= month) & (d.end > month) & (d.fracture > month)].copy()
    g["treated"] = g.start.le(month).astype(int)
    g["dialysis_months"] = month - g.dialysis
    g["time"] = np.minimum(g.fracture, g.end) - month
    g["event"] = np.select(
        [g.fracture.le(g.end), g.death_flag.eq(1)], [1, 2], default=0
    )
    g["known"] = g.event.ne(0) | g.time.ge(36)
    g["case"] = (g.event.eq(1) & g.time.le(36)).astype(int)
    return g


def inputs(d, arm):
    g = d.loc[d.known & d.treated.eq(arm)].sort_values("person")
    raw = g[[*FEATURES, "case"]].to_numpy(dtype=float)
    tokens = g.person.to_numpy(dtype="U64")
    assert np.isfinite(raw).all() and (raw.std(0) > 0).all()
    digest = hashlib.sha256(
        "\n".join(tokens).encode() + raw.astype("<f8").tobytes()
    ).hexdigest()
    return raw, tokens, digest


def save(frame, name, write):
    path = HERE / name
    content = frame.to_csv(index=False, float_format="%.12g", lineterminator="\n")
    if write:
        path.write_text(content)
    else:
        assert path.read_text() == content, name
