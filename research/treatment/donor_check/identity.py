"""Check OP3 outside hits, recorded pitavastatin structures and exposure scale."""

import argparse

import numpy as np
import pandas as pd

from design import structures
from donor_io import CACHE, cutoff, read, save, sha
from measure import add_score, log_cpm

PIT = "Pitavastatin Calcium"
PARENT = "VGYFMXBACGZSIL-MCBHFWOFSA-N"
UNKNOWN = "VGYFMXBACGZSIL-RTBURBONSA-N"
SALT = "BRD-K30097969"
OLD = "BRD-K75958547"


def link():
    from rdkit import Chem, rdBase
    from rdkit.Chem import Descriptors
    from rdkit.Chem.MolStandardize import rdMolStandardize as rd

    f = CACHE / "compoundinfo_beta.txt"
    if sha(f) != "a71fca6de41dcc46a5063858be7e04155f3c09832c8b3fb35814f03db8d9fdff":
        raise ValueError("catalog")
    t = pd.read_csv(f, sep="\t")
    b = structures(read("blood_wells.csv.gz")).set_index("drug").loc[PIT]
    rows = []

    def add(k, s, stored, material):
        m = Chem.MolFromSmiles(s)
        with rdBase.BlockLogs():
            recomputed = Chem.MolToInchiKey(m)
            if k == SALT:
                pieces = Chem.GetMolFrags(
                    rd.MetalDisconnector().Disconnect(m), asMols=True
                )
                names = sorted(Chem.MolToSmiles(z) for z in pieces)
                if len(names) != 3 or names.count("[Ca+2]") != 1:
                    raise ValueError("calcium")
                parents = [
                    rd.Uncharger().uncharge(z) for z in pieces if z.GetNumAtoms() > 1
                ]
                if len(parents) != 2 or any(
                    Chem.MolToInchiKey(z) != PARENT for z in parents
                ):
                    raise ValueError("parent")
                m = parents[0]
            key = Chem.MolToInchiKey(m)
        rows.append(
            {
                "id": k,
                "material": material,
                "source_smiles": s,
                "recorded": stored,
                "recomputed": recomputed,
                "parent": key,
                "full_match": key == PARENT,
                "mw": Descriptors.MolWt(m),
                "double_bonds_E": sum(
                    x.GetStereo() == Chem.BondStereo.STEREOE for x in m.GetBonds()
                ),
            }
        )

    add(b.sm_lincs_id, b.SMILES, None, PIT)
    for a in t[t.cmap_name == "pitavastatin"].sort_values("pert_id").itertuples():
        add(a.pert_id, a.canonical_smiles, a.inchi_key, a.cmap_name)
    return pd.DataFrame(rows)


def comparisons():
    t = read("paired_controls.csv.gz")
    layout = read("layout.csv")
    names = set(layout.loc[layout.direct_count == 3, "drug"]) | {
        "Atorvastatin",
        "Azacitidine",
    }
    df = t[t.drug.isin(names) & t.eligible].copy().reset_index(drop=True)
    with np.load(CACHE / "blood_landmarks.npz", allow_pickle=False) as z:
        x, total, genes = z["values"], z["total"], z["genes"]
        index = pd.MultiIndex.from_arrays([z["panel"], z["ids"]])
    p = df.panel.replace({"myeloid50": "myeloid"})
    a = index.get_indexer(pd.MultiIndex.from_arrays([p, df.id]))
    b = index.get_indexer(pd.MultiIndex.from_arrays([p, df.vehicle]))
    if min(min(a), min(b)) < 0:
        raise ValueError("position")
    df["relative_share"] = (df.cells / df.total) / (df.control_cells / df.control_total)
    v = add_score(
        df, log_cpm(x[a], total[a]) - log_cpm(x[b], total[b]), genes, "same row"
    )
    v["above"] = v.direct > cutoff()
    v["pg_above"] = v.particle > cutoff()
    return v


def analyze(check):
    f = read("identity.csv").set_index("id")
    if (
        len(f) != 3
        or set(f.parent) != {PARENT, UNKNOWN}
        or f.at[OLD, "parent"] != UNKNOWN
        or f.at[OLD, "recorded"] != PARENT
    ):
        raise ValueError("identity")
    q = read("../extended/signatures.csv.gz")
    prior = q[q.pert_id.isin([SALT, OLD])]
    if set(prior.key) != {UNKNOWN} or set(prior.pert_id) != {OLD}:
        raise ValueError("old observations")
    mw = f.loc[SALT, "mw"]
    out = []
    # PK review, p.6. Also test the higher unbound percentage on label p.10.
    for binding in [99.6, 99.5, 99.4]:
        total = 82 / mw
        free = total * (1 - binding / 100)
        out.append(
            {
                "parent": PARENT,
                "ng_ml": 82,
                "mw": mw,
                "bound_percent": binding,
                "total_uM": total,
                "free_uM": free,
                "op3_uM": 1,
                "multiple": 1 / free,
                "prior_min": prior.pert_dose.min(),
                "old_levels_at_or_below": int((prior.pert_dose <= free).sum()),
            }
        )
    save("pitavastatin.csv", pd.DataFrame(out), check)
    d = read("other_cells.csv")
    t = (
        d.assign(thin=d.relative_share < 0.80)
        .groupby(["drug", "panel"])
        .agg(
            donors=("unit", "nunique"),
            wells=("id", "size"),
            thin=("thin", "sum"),
            passed=("above", "sum"),
            pg_passed=("pg_above", "sum"),
            median=("direct", "median"),
            pg_median=("particle", "median"),
        )
        .reset_index()
    )
    if (t.donors != t.wells).any():
        raise ValueError("repeats")
    save("other_summary.csv", t, check)
    print(t[t.drug.isin([PIT, "Atorvastatin"])].round(4).to_string(index=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--prepare", action="store_true")
    a = ap.parse_args()
    if a.prepare:
        save("identity.csv", link(), not a.write)
        save("other_cells.csv", comparisons(), not a.write)
    analyze(not a.write)
