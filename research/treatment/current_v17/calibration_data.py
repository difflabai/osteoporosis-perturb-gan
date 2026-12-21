"""Read frozen signed CellGemma predictions and their paired assay measurements."""

from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import calibration_core as c
    from calibration_core import EXPECTED, HERE, ROOT, STATES, D, merged_ids, read, unit
require_local(c)

with local_imports():
    import blood_lab as src
require_local(src, src.ch, src.bv)
B = HERE / "blood"
FILES = [
    B / "choices.json",
    B / "forecast.json",
    B / "axes.csv.gz",
    B / "second/cohort.csv",
    B / "compounds.csv",
    HERE / "blood_lab.py",
    HERE / "blood_choose.py",
    ROOT / "donor_check/blood_wells.csv.gz",
]
SOURCES = ["vehicle", "56815_direct", "56815_projected", "56815_generated", "tissue"]


def blocks():
    wells = src.bv.read("blood_wells.csv.gz")
    wells["block"] = wells.groupby("unit").plate.rank(method="dense").astype(int)
    h = wells[wells.kind.eq("test")]
    if (
        not h.groupby("drug")[["block", "well"]].nunique().eq(1).all().all()
        or not h.groupby("drug").unit.nunique().eq(3).all()
    ):
        raise ValueError("Unpaired positions")
    return (
        h.drop_duplicates("drug")
        .set_index("drug", verify_integrity=True)
        .block.map(lambda x: f"Block {x}")
    )


def panel():
    ax, drugs, v, _, _ = src.ch.frozen()
    f = read(B / "second/cohort.csv")
    if (
        not f.inchikey.equals(drugs.inchikey)
        or not drugs.eligible.equals(f.eligible)
        or not drugs.level.eq(1).all()
    ):
        raise ValueError("Changed blood roster")
    i = np.flatnonzero(drugs.eligible)
    q = drugs.loc[i]
    ids = q.drug + " (" + q.inchikey + ")"
    z = pd.DataFrame(
        {
            "id": ids,
            "sample": ids,
            "name": q.drug,
            "block": q.drug.map(blocks()),
            "um": q.level,
            "key": q.inchikey,
            "smiles": q.SMILES,
            "earlier": f.loc[i, "family"],
        }
    ).reset_index(drop=True)
    views = {k: v[s][i] - v[s][-1] for k, s in zip(STATES, SOURCES, strict=True)}
    return z, pd.Series(ax.index, name="gene"), -ax[src.ch.REF].to_numpy(), views


def arguments(p):
    p.add_argument("folder", type=Path)


def measure(t, genes, a):
    tag, u, x, _ = next(src.profiles(a.folder, genes))
    if tag != "myeloid":
        raise ValueError("Changed cell type")
    donor = []
    for who in sorted(u.unit.unique()):
        v = (
            u[u.kind.eq("test") & u.unit.eq(who)]
            .reset_index()
            .set_index("drug", verify_integrity=True)
            .loc[t.name]
        )
        if not v.eligible.all() or not np.array_equal(v.level, t.um):
            raise ValueError("Changed dose or cells")
        donor.append(x[v["index"].to_numpy()])
    if len(donor) != 3:
        raise ValueError("Changed donors")
    return np.mean(donor, 0), [
        (np.mean([a for j, a in enumerate(donor) if j != i], 0), y)
        for i, y in enumerate(donor)
    ]


def load():
    t, genes, d, views = panel()
    if (
        (len(t), len(genes)) != EXPECTED[D]
        or not genes.is_unique
        or not t["sample"].is_unique
        or t.isna().any().any()
    ):
        raise ValueError("Changed assay or missing data")
    if (
        set(views) != set(STATES)
        or any(
            z.shape != EXPECTED[D] or not np.isfinite(z).all() for z in views.values()
        )
        or (t.um <= 0).any()
        or not np.isfinite(t.um).all()
        or len(d) != len(genes)
        or t.block.nunique() != 2
    ):
        raise ValueError("Changed features")
    t["family"] = merged_ids(t)
    if (
        t.groupby("key").family.nunique().max() != 1
        or not t.groupby("earlier").family.nunique().eq(1).all()
    ):
        raise ValueError("Split chemical family")
    rows = t.groupby("id")
    if (
        not rows.size().eq(2 if D == "alz" else 1).all()
        or not rows["block"].nunique().eq(1).all()
    ):
        raise ValueError("A choice spans plates")
    if D == "alz" and not all(set(a.um) == {1, 10} for _, a in rows):
        raise ValueError("Missing amount")
    return t, genes, unit(d, center=D != "copd"), views


if __name__ == "__main__":
    t, genes, d, v = load()
    print(
        D,
        len(genes),
        "genes",
        t.family.nunique(),
        "families",
        t.id.nunique(),
        "choices",
        len(t),
        "rows",
    )
    for name in sorted(t.block.unique()):
        tr, te = c.split(t, name, 1)
        print(name, len(te), len(tr), t.family.iloc[tr].nunique(), "training families")
