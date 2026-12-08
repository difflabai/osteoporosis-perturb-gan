"""The development sample retains measured density on its original physical scale."""

import hashlib
import sys
from functools import partial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "first_fracture_review"))
from cohort import table
from survey import module, participants

save = partial(table, directory=HERE)
FEATURES = ["Age", "weight", "BMI", "CORTIS"]
CUT = 0.577


def density(cache, cycle, pts):
    x = module(cache, f"DXXFEM_{cycle}").reindex(pts.index)
    return x.DXXNKBMD.where(x.DXAFMRST.eq(1)).rename("density")


def development(cache):
    people = participants(cache, "J")
    bmd = density(cache, "J", people)
    measured = people[FEATURES].join(bmd).dropna()
    assert (
        len(people) == 604
        and len(measured) == 462
        and (measured.density <= CUT).sum() == 59
    )
    raw = measured.to_numpy(dtype=float)
    digest = hashlib.sha256(np.asarray(raw, dtype="<f8").tobytes()).hexdigest()
    return people, bmd, measured, raw, digest


def ost(pts):
    return np.trunc(0.2 * (pts.weight - pts.Age)).astype(int)
