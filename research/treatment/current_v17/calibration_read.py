"""Verify the registered interpretation of the original assay after choices are frozen."""

import numpy as np

from iteration_scope import local_imports, require_local

with local_imports():
    import calibration_fit as fit
    from calibration_core import HERE, read
require_local(fit)
import pandas as pd

SOURCES = [HERE / "blood/assay.csv", HERE / "blood/second/exposure.csv"]


def read_assay(t):
    assay = read(SOURCES[0])
    obs = assay[assay.panel.eq("myeloid") & assay.enough]
    exp = read(SOURCES[1])
    limits = exp[
        ["inchikey", "drug", "projects", "names", "min_uM", "max_uM", "blood_estimate"]
    ]
    x = obs.merge(limits, on=["inchikey", "drug"], validate="1:1")
    x = x.set_index("inchikey", verify_integrity=True).loc[t.key].reset_index()
    if len(obs) != len(x) or not x.drug.equals(t.name) or not x.units.eq(3).all():
        raise ValueError("Unmatched donors")
    if not x.passes.equals(x.above.eq(3) & x.plate_ok.eq(3) & x.share_ok.eq(3)):
        raise ValueError("Unconfirmed donor outcome")
    return x.assign(
        id=t.id,
        target=pd.to_numeric(x.minimum),
        outcome=np.where(x.passes, "pass", "fail"),
    )


def observations(t):
    labels = read_assay(t)
    if (
        set(t.id) != set(labels.id)
        or not labels.id.is_unique
        or not np.isfinite(labels.target).all()
        or not labels.outcome.isin(["pass", "fail", "unknown"]).all()
    ):
        raise ValueError("Lost or missing assessment")
    return labels


if __name__ == "__main__":
    labels = observations(fit.frozen()[0])
    print(labels.outcome.value_counts())
