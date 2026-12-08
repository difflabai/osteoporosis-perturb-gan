"""Read only the public study variables used to forecast postfracture daily function."""

import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ENDS = ("month1", "month6", "year1", "year1_with_death")
SCORES = ["BARTHEL_INDEX_1Month", "BARTHEL_INDEX_6Month", "BARTHEL_INDEX_1year"]
DEATH = ["Death_Discarge", "Death_1Month", "Death_6Month", "Death_1year"]


def source(cache, name):
    entry = json.loads((HERE / "sources.json").read_text())[name]
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / name
    if not path.exists():
        with urlopen(entry["url"], timeout=45) as r:
            data = r.read()
        if hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise ValueError(f"Upstream bytes changed for {name}")
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"Source differs for {name}")
    return path


def table(df, name, write):
    value = df.to_csv(index=False, float_format="%.10g", lineterminator="\n")
    p = HERE / name
    if write:
        p.write_text(value)
    elif p.read_text() != value:
        raise ValueError(f"Result differs for {name}")


def read_site(cache, site):
    import pyreadstat

    field = "BARTHEL_INDEX_PRIOR"
    f, _ = pyreadstat.read_sav(
        source(cache, "peerj-08-9215-s001.sav"),
        usecols=["HOSPITAL", field, *SCORES, *DEATH],
    )
    d = f.loc[f.HOSPITAL.eq(site)].copy()
    d["record"] = d.index + 1
    d = d.rename(columns={field: "baseline"})
    dead = d[DEATH].to_numpy()
    assert np.isin(dead, [0, 1]).all() and (np.diff(dead, axis=1) >= 0).all()
    audit = []
    for k, score, death in zip(ENDS[:3], SCORES, DEATH[1:], strict=True):
        mask = d[death].eq(1)
        audit.append(
            (
                site,
                k,
                len(d),
                mask.sum(),
                d.loc[mask, score].notna().sum(),
                d.loc[~mask, score].isna().sum(),
            )
        )
        d[k] = d[score].mask(mask)
    d["year1_with_death"] = d.year1.mask(d.Death_1year.eq(1), 0)
    out = d[["record", "baseline", *ENDS]].copy()
    for k in ["baseline", *ENDS]:
        vals = out[k].dropna().to_numpy()
        assert np.all((vals >= 0) & (vals <= 100)) and np.all(vals % 5 == 0)
    audit = pd.DataFrame(
        audit,
        columns=[
            "site",
            "visit",
            "enrolled",
            "dead",
            "scores_present_in_dead",
            "missing_in_survivors",
        ],
    )
    return out, audit, sorted(f.index[f.HOSPITAL.eq(1)] + 1)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("site", type=int, choices=[0, 1])
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    d, counts, holdout = read_site(a.cache, a.site)
    table(d, "development.csv" if a.site == 0 else "heldout.csv", a.write)
    table(counts, f"site{a.site}_flow.csv", a.write)
    table(
        pd.DataFrame({"record": holdout}),
        "reserved_records.csv",
        a.write if a.site == 0 else False,
    )
