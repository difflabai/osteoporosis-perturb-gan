"""Join baseline predictors and label only explicitly requested participants."""

import hashlib
import sys
from functools import partial
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "first_fracture_review"))
from cohort import table
from survey import CDC, module, participants

save = partial(table, directory=HERE)
FEATURES = ["age", "neck", "loss_cm"]
HASHES = {
    "RXQ_RX_H": "ca9801043c20b2074e20baf73130e1ce25c4115f2270649997f6c2ef936b23b6",
    "DXXSPN_H": "71d4f9062d5c12d0108c071036cebb0e9fb53fff368d569c734b350b5950ceca",
    "WHQ_H": "382b46fbd46ac9a0282a15aa2e8c978a8ee594a96eb50b29fede424b593f7cc1",
    "DXXFRX_H": "c9409f512535c14256d45ca8b2a2cd1f370340cd96ff44535b5fb584d892d733",
    "DXXVFA_H": "60afbae22b19294a55820af4209a06fafeb42cc0fa17d8c9047dcd45e1f6bc84",
}
LEVELS = [f"T{i}" for i in range(4, 13)] + [f"L{i}" for i in range(1, 5)]


def release(cache, code):
    path = cache / (code + ".xpt")
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with urlopen(CDC.format(year=2013) + "/" + path.name, timeout=45) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != HASHES[code]:
            raise ValueError("Source changed: " + code)
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[code]:
        raise ValueError("Source changed: " + code)
    d = pd.read_sas(path).set_index("SEQN", verify_integrity=(code != "RXQ_RX_H"))
    d.index = d.index.astype(int)
    return d


def baseline(cache, sex=2):
    reserved = participants(cache, "H").index
    old = pd.read_csv(HERE.parent / "femoral_neck_screen" / "forecasts.csv").set_index(
        "SEQN"
    )
    assert reserved.equals(old.index) and len(reserved) == 609
    d = (
        module(cache, "DEMO_H")
        .query("RIAGENDR==@sex and RIDSTATR==2 and RIDAGEYR>=50")[
            ["RIDAGEYR", "SDMVSTRA", "SDMVPSU"]
        ]
        .rename(columns={"RIDAGEYR": "age"})
    )
    fem = module(cache, "DXXFEM_H")
    d["neck"] = fem.DXXNKBMD.where(fem.DXAFMRST.eq(1))
    ht = module(cache, "BMX_H").BMXHT
    recalled = release(cache, "WHQ_H").WHD130
    d["loss_cm"] = recalled.where(recalled.between(40, 90)) * 2.54 - ht
    r = release(cache, "DXXFRX_H").reindex(d.index)
    d["reported_adult_fracture"] = r.DXXPRVFX
    for label, yes, no in [
        ("hip", "DXXFRAX1", "DXXFRAX3"),
        ("major", "DXXFRAX2", "DXXFRAX4"),
    ]:
        d[label] = r[yes].where(r.DXXPRVFX.eq(1), r[no]).where(r.DXXPRVFX.isin([1, 2]))
    d["old_cutoff"] = old.cutoff_selected
    d["reserved"] = d.index.isin(reserved)
    return d.sort_index()


def male_target(cache):
    d = baseline(cache, sex=1)
    bm = module(cache, "BMX_H").reindex(d.index)
    osq = module(cache, "OSQ_H").reindex(d.index)
    keep = (
        d.age.ge(60)
        & bm.BMXBMI.between(10, 70)
        & bm.BMXWT.gt(0)
        & osq[["OSQ010A", "OSQ010B", "OSQ010C", "OSQ060"]].eq(2).all(axis=1)
        & osq.OSQ130.isin([1, 2])
    )
    target = d[keep].dropna(subset=FEATURES + ["hip", "major"])
    assert not target.reserved.any()
    return target


def readings(cache, ids):
    d = release(cache, "DXXVFA_H").reindex(ids)
    grades = pd.DataFrame(index=ids)
    for level in LEVELS:
        grade = d[f"DXX{level}FX"].round()
        valid = d[f"DXX{level}CC"].round().eq(0) & d.DXDLSPST.isin([1, 2])
        grades[level] = grade.where(valid & grade.isin([0, 1, 2, 3]))
    n = grades.count(axis=1)
    highest = grades.max(axis=1)
    count = grades.ge(2).sum(axis=1)
    known = highest.ge(2) | n.eq(len(LEVELS))
    out = pd.DataFrame(
        {
            "valid_levels": n,
            "max_observed_grade": highest,
            "confirmed_levels": count,
            "positive": highest.ge(2),
            "resolved": known,
        }
    )
    return out


def cohorts(cache):
    d = baseline(cache)
    full = d.dropna(subset=FEATURES + ["hip", "major"])
    src = full[~full.reserved].copy()
    labels = readings(cache, src.index)
    train = src.join(labels).loc[lambda v: v.resolved]
    target = full[full.reserved]
    assert len(train.index.intersection(d[d.reserved].index)) == 0
    return train, target


def class_data(train, label):
    group = train[train.positive.eq(label)]
    data = group[FEATURES].to_numpy(float)
    return (
        data,
        group.index.to_numpy(),
        hashlib.sha256(data.astype("<f8").tobytes()).hexdigest(),
    )
