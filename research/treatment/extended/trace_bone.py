"""Trace every archived 24-hour record for the exact form of bortezomib in range.

Diagnostic only. Excluded records and other cell types cannot replace THP1.
"""

import argparse
import os
from pathlib import Path

import h5py
import numpy as np

from compare import HERE, ROOT, read
from roster import catalogue

# isort: off
from measurements import opposition, read_matrix
# isort: on


def build():
    listing = read(HERE / "enrolled.csv").set_index("key").loc["CHEMBL325041"]
    eligible = read(HERE / "signatures.csv.gz").query("key=='CHEMBL325041'")
    assert (
        eligible.inchikey.eq(listing.inchikey).all() and eligible.pert_id.nunique() == 1
    )
    meta = catalogue.info()
    t = meta[
        meta.pert_id.eq(eligible.pert_id.iloc[0])
        & meta.pert_time.eq(24)
        & meta.pert_dose.gt(0)
        & meta.pert_dose.le(listing.peak)
    ].copy()
    t = t.sort_values(["cell_iname", "pert_dose", "sig_id"]).reset_index(drop=True)
    root = Path(os.environ["LINCS"])
    with h5py.File(root / "cp_coeff_mat.gctx") as f:
        ids = f["0/META/COL/id"][:].astype(str).ravel()
    t["archived"] = t.sig_id.isin(ids)
    t["eligible"] = t.sig_id.isin(eligible.sig_id)
    primary = t.cell_iname.eq("THP1")
    assert t.eligible.eq(primary & t.archived & t.qc_pass.eq(1)).all()
    # Only score excluded results in the target line, plus all quality-passing comparisons.
    mask = t.archived & (primary | t.qc_pass.eq(1))
    ref = read(ROOT / "repurpose/contrasts.csv.gz").set_index("gene")
    y = read_matrix(
        root, t.loc[mask, "sig_id"].to_numpy(str), ref.index.to_numpy(str)
    ).to_numpy(float)
    for col in ref:
        t.loc[mask, col] = opposition(y, ref[col].to_numpy(float))
    np.testing.assert_allclose(
        t.loc[t.eligible, "direct"],
        read(HERE / "results.csv").query("key=='CHEMBL325041'").high_score,
    )
    assert t.eligible.sum() == 1
    return t[
        [
            "sig_id",
            "pert_id",
            "cell_iname",
            "pert_dose",
            "nsample",
            "is_hiq",
            "qc_pass",
            "archived",
            "eligible",
            *ref.columns,
        ]
    ]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    f = HERE / "bortezomib.csv"
    b = build().to_csv(index=False, float_format="%.14g").encode()
    if p.parse_args().check:
        if f.read_bytes() != b:
            raise ValueError(f)
    else:
        f.write_bytes(b)
