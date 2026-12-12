"""Reuse the fixed regression trained on activity in eight untreated osteoclast donors."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from probes import ASSAY, HERE, save

sys.path.insert(0, str(HERE.parent))
from estimate import gradient
from freeze import data, groups, receipt, record, source

TARGETS = ["FFAR4", "FFAR2", "GPR84", "GPR35"]


def prepare(folder, repo, write):
    x, z = data(folder, repo)
    record("forecast", receipt(z), False)
    actual = source(folder, "OC_activity.txt").set_index("Donor")
    y = actual.loc[["Donor" + str(n) for n in x.index], "Resorption"].to_numpy(float)
    assert len(y) == 8 and np.isfinite(y).all()
    coeff = {}
    for label, tr, te in groups():
        assert not set(te).intersection(tr)
        coeff[label] = -gradient(x.values[tr], y[tr])
    sig = pd.DataFrame(coeff, index=x.columns)
    # Preserve exactly the basis on which the prior 14 compound comparison was run.
    d = pd.read_csv(
        HERE.parents[1] / "bisphosphonate/predicted.csv.gz", index_col="gene"
    )
    ix = x.columns.intersection(d.index)
    legacy = pd.read_csv(HERE.parent / "transfer.csv", index_col="name")
    inputs = d.loc[ix].to_numpy()
    for label in coeff:
        target = sig.loc[ix, label].to_numpy()
        yhat = (
            inputs.T @ target / np.linalg.norm(target) / np.linalg.norm(inputs, axis=0)
        )
        np.testing.assert_allclose(
            legacy.loc[d.columns, label], yhat, rtol=1e-6, atol=1e-9
        )
    base = pd.DataFrame(
        [
            {
                "name": drug,
                "gene": gene,
                "n": len(x),
                "available": gene in x,
                "mean": x[gene].mean() if gene in x else np.nan,
                "median": x[gene].median() if gene in x else np.nan,
            }
            for drug, gene in zip(ASSAY, TARGETS, strict=True)
        ]
    )
    save(HERE, "function.csv.gz", sig.rename_axis("gene").reset_index(), write)
    save(HERE, "abundance.csv", base, write)
    print(base.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("bone", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    prepare(a.folder, a.bone, a.write)
