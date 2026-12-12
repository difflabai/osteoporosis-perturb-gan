"""Treat day 0 and day 9 as the two states. Intermediate stages inform only the training PCA."""

import sys
from pathlib import Path

import numpy as np

from projection import reduced

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
import cohorts

# Every fold includes paired baseline and mature samples from at least one withheld donor.
GROUPS = ((1, 4, 5), (2, 6, 7), (3, 8))


def get_data(folder):
    cohorts.DATA = folder
    matrix, meta = cohorts.osteoclast()
    assert matrix.index.equals(meta.index)
    return matrix, meta


def build(matrix, meta, fold):
    test = np.asarray(GROUPS[fold])
    donor = meta.donor.to_numpy(dtype=int)
    train = np.setdiff1d(donor, test)
    labels = meta.day.eq(9).to_numpy(dtype=int)
    keep = meta.day.isin([0, 9]).to_numpy()
    return reduced(
        f"fold{fold}", matrix, labels, donor, train, test, endpoint_rows=keep
    )


def spaces(folder):
    matrix, meta = get_data(folder)
    assert sorted(sum(GROUPS, ())) == sorted(set(meta.donor))
    for fold in range(len(GROUPS)):
        yield build(matrix, meta, fold)[0]


def external(folder, space):
    cohorts.DATA = folder
    matrix, meta = cohorts.external_osteoclast()
    reference, mean = build(*get_data(folder), int(space.name[-1]))
    assert reference.signature() == space.signature()
    # The sample numbering is not a pair identifier.
    group = meta["cell type"].eq("OC-like cells").to_numpy(dtype=int)
    x = matrix.reindex(columns=space.genes).to_numpy(dtype=float)
    coord = (np.where(np.isfinite(x), x, mean) - mean) @ space.dual
    return [("GSE225974", coord, group, meta.index.to_numpy(dtype=str))]
