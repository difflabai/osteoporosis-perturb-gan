"""Recover drug-specific responses and project the prior directions at 10 µM."""

import argparse
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from library import HERE, ROOT, emit, read

sys.path.insert(0, str(ROOT / "wider_tests"))
import recover
from inputs import MAIN, project, tissue
from signature import mean_lines, unit

GENES = ("ACP5", "CTSK", "MMP9", "TNFRSF11A")
PANEL = "Four inferred genes"
DIRECT = "Two measured genes"


def marker_table(folder):
    z = read("selected.csv.gz")
    genes = np.load(folder / "genes.npy")
    rows = np.load(folder / "rows.npy")
    x = np.load(folder / "values.npy", mmap_mode="r")
    terms = pd.Index(genes).get_indexer(GENES)
    if min(terms) < 0 or not z.sig_id.is_unique:
        raise ValueError("Changed genes or signatures")
    out = []
    for level, selected in [("near", z.distance.le(1)), ("exact", z.distance.eq(0))]:
        for key, q in z[selected].groupby("key", sort=True):
            if not q.pert_dose.between(5, 20).all() or (
                level == "exact" and not q.pert_dose.eq(10).all()
            ):
                raise ValueError("Level outside panel")
            code, _ = pd.factorize(q.cell_iname, sort=True)
            loc = pd.Index(rows).get_indexer(q.row)
            if min(loc) < 0:
                raise ValueError("Unknown signature")
            v = unit(mean_lines(unit(x[loc]), code))[terms]
            out.append(dict(key=key, pool=level, **dict(zip(GENES, v, strict=True))))
    return pd.DataFrame(out)


def axes():
    df = read("vectors.csv.gz").set_index(["key", "pool"])
    m = read("amounts.csv").set_index(["key", "pool"])
    g = read("components.csv").set_index(["key", "pool"])
    if not df.index.equals(m.index) or set(
        m[m.index.get_level_values(1).isin(["near", "exact"])].index
    ) != set(g.index):
        raise ValueError("Unmatched RNA")
    b = m.loc[g.index]
    np.testing.assert_allclose(g.mean(axis=1), -b.breakdown_best, atol=1e-10)
    a, n = project(
        df.loc[g.index], tissue()[["Disease reversal", "ParticleGAN reversal", MAIN]]
    )
    a["Coverage"] = b.lines
    a[DIRECT] = -b.formation_measured
    a[PANEL] = g.mean(axis=1)
    for gene in GENES:
        a["Without " + gene] = g.drop(columns=gene).mean(axis=1)
    if not np.isfinite(a.to_numpy()).all():
        raise ValueError("Missing component")
    return a.reset_index(), n


def build(folder, extract=False, check=False):
    if extract:
        # The shared extractor is normally invoked once from the airway repo.
        # Supply only this roster, in a separate cache, for the additional study.
        with patch.multiple(recover, D="copd", projects=lambda: [HERE]):
            recover.create(folder)
    with patch.multiple(recover, HERE=HERE, ANCHOR=10.0, emit=emit):
        if recover.D != "osteo":
            raise ValueError("Not the original bone study")
        recover.assemble(folder, check)
    emit("components.csv", marker_table(folder), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path)
    p.add_argument("--extract", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.cache:
        build(a.cache, a.extract, a.check)
    elif a.extract:
        p.error("Choose a separate cache")
    table, counts = axes()
    emit("axes.csv", table, a.check)
    print(counts, table.pool.value_counts().to_dict())
