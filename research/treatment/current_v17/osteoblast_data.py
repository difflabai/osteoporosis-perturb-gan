"""Reconcile names and close chemical families without using target activities."""

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, rdBase
from rdkit.Chem.MolStandardize import rdMolStandardize as std
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

import osteoblast_lookups as look
import osteoblast_names as names
from osteoblast_lookups import ROOT
from warning_fit import cr, s

PLAN = "9ce1debdef3c63d767ff52ef3086b023c4fb2ac6"
RAW = "pubchem.json.gz"
CAUTION = re.compile(
    r"(?i)bacitracin|gentamicin|colistin|ivermectin|neomycin|nystatin|kitasamycin|gramicidin|polymyxin|tyrothricin|estr[o]?gens,|bleomycin|cyclodextrin|teicoplanin|spinosad|filipin|lincomycin B|abamectin|polysorbate|tannic acid|digitonin|amphotericin complex|\bcomplex\b|\bmixture\b|sennosides|polyethylene glycol|sulfomix|saponin"
)
SOLVENTS = [
    # Benzoate, tromethamine, propylene glycol, meglumine, benzathine,
    # sulfosalicylate, ethanolamine and two hydroxynaphthoate salts in S1.
    "O=C(O)c1ccccc1",
    "C(C(CO)(CO)N)O",
    "CC(CO)O",
    "CNCC(O)C(O)C(O)C(O)CO",
    "c1ccccc1CNCCNCc1ccccc1",
    "C1=CC(=C(C=C1S(=O)(=O)O)C(=O)O)O",
    "NCCO",
    "C1=CC=C2C=C(C(=CC2=C1)C(=O)O)O",
    "C1=CC=C2C(=C1)C=CC(=C2O)C(=O)O",
    "[Na+]",
    "[K+]",
    "[Li+]",
    "[Mg+2]",
    "[Ca+2]",
    "[Cl-]",
    "[Br-]",
    "[I-]",
    "[NH4+]",
    "Cl",
    "Br",
    "I",
    "O",
    "O=S(=O)(O)O",
    "OP(=O)(O)O",
    "O=[N+]([O-])O",
    "[O-][N+](=O)[O-]",
    "CS(=O)(=O)O",
    "O=S(=O)(O)c1ccccc1",
    "Cc1ccc(S(=O)(=O)O)cc1",
    "CC(=O)O",
    "OC(=O)C(=O)O",
    "OC(=O)CCC(=O)O",
    "OC(=O)C=CC(=O)O",
    "OC(=O)C(O)C(O)C(=O)O",
    "OC(=O)CC(O)(CC(=O)O)C(=O)O",
    "OC(=O)CC(O)C(=O)O",
    "CC(O)C(=O)O",
    "COS(=O)(=O)O",
    "OCCS(=O)(=O)O",
]


def neutral(m):
    return std.Uncharger().uncharge(m)


def label(m):
    return Chem.MolToSmiles(neutral(m), isomericSmiles=False)


INERT = {label(Chem.MolFromSmiles(s)) for s in SOLVENTS}


def parent(v):
    mol = Chem.MolFromSmiles(v["SMILES"])
    if not mol or Chem.MolToInchiKey(mol) != v["InChIKey"]:
        return "structure mismatch", None
    parts = Chem.GetMolFrags(mol, asMols=True)
    if len(parts) > 1:
        keep = [p for p in parts if label(p) not in INERT]
        if not keep or len({Chem.MolToSmiles(neutral(p)) for p in keep}) != 1:
            return "multiple or unresolved components", None
        mol = keep[0]
    if any(
        x.GetAtomicNum() not in (1, 5, 6, 7, 8, 9, 14, 15, 16, 17, 35, 53)
        for x in mol.GetAtoms()
    ):
        return "nonstandard component", None
    if (
        sum(atom.GetAtomicNum() == 6 for atom in mol.GetAtoms()) < 4
        or mol.GetNumHeavyAtoms() > 90
    ):
        return "outside small molecule panel", None
    a = neutral(std.FragmentParent(mol))
    Chem.SanitizeMol(a)
    text = Chem.MolToSmiles(a)
    key = Chem.MolToInchiKey(a)
    if Chem.MolToInchiKey(Chem.MolFromSmiles(text)) != key or not re.fullmatch(
        "[A-Z]{14}-[A-Z]{10}-[A-Z]", key
    ):
        raise ValueError("Unstable parent")
    return "include", {
        "smiles": text,
        "key": key,
        "cid": v["CID"],
        "registered": v["InChIKey"],
        "components": len(parts),
        "form_changed": key != v["InChIKey"],
    }


def cache(folder, frame):
    """Retain every response used for a decision, including failed lookups."""
    urls = sorted(
        {
            k
            for q in frame["query"]
            for k in [q, *names.variants(q).values()]
            if not look.code(k)
        }
    )
    records = {}
    for code in urls:
        data = json.loads(look.path(folder, code).read_text())
        if (
            data["query"] != code
            or data["status"] not in (200, 400, 404)
            or (data["status"] == 200) != bool(data["records"])
        ):
            raise ValueError("Name query or status")
        records[code] = {"status": data["status"], "records": data["records"]}
    return records


def decide(records, q):
    if look.code(q):
        return {"reason": "library code", "matches": 0}
    hits = records[q]["records"]
    base = {"reason": "not found", "matches": len(hits)}
    if CAUTION.search(q):
        return dict(base, reason="unsuitable identity")
    variants = names.variants(q)
    if len(hits) > 1:
        return dict(base, reason="ambiguous name")
    if not variants:
        if not hits:
            return base
        status, d = parent(hits[0])
        return dict(base, reason=status, mode="original", used=q, **(d or {}))

    # Do not silently prefer the name to the registry number or vice versa.
    ids = []
    if hits:
        status, item = parent(hits[0])
        if not item:
            return dict(base, reason=status)
        ids.append(("as printed", q, item))
    for k, v in variants.items():
        found = records[v]["records"]
        if len(found) > 1:
            return dict(base, reason="ambiguous alternative")
        if not found:
            continue
        status, d = parent(found[0])
        if not d:
            return dict(base, reason=status)
        ids.append((k, v, d))
    if "cas" in variants and len(ids) != 2 + len(hits):
        return dict(base, reason="incomplete registry pair")
    if not ids:
        return base
    if len({d["key"] for _, _, d in ids}) != 1:
        return dict(base, reason="identity disagreement")
    mode, v, d = ids[0]
    return dict(
        base,
        reason="include",
        mode="registry pair" if "cas" in variants else mode,
        used=v,
        **d,
    )


def link(frame, records):
    ans = []
    for q in sorted(set(frame["query"])):
        row = decide(records, q)
        ans.append(dict(query=q, **row))
    x = frame.merge(pd.DataFrame(ans), on="query", how="left", validate="many_to_one")
    if (
        x.reason.isna().any()
        or not x.reason.eq("include").equals(x.key.notna())
        or len(x) != 2214
    ):
        raise ValueError("Lost rows")
    return x


def groups(t):
    # Build the family graph on all parent records, before any target outcome.
    chem, old = cr.roster.chemistry(t)
    enum = std.TautomerEnumerator()
    taus = [
        Chem.MolToSmiles(enum.Canonicalize(Chem.MolFromSmiles(x)), isomericSmiles=False)
        for x in t.smiles
    ]
    pairs = set()
    for col in (old, taus):
        seen = {}
        for j, k in enumerate(col):
            pairs.add((j, seen.setdefault(k, j)))
    i, j = zip(*pairs, strict=True)
    edges = csr_matrix((np.ones(len(i)), (i, j)), shape=(len(t), len(t)))
    _, labs = connected_components(edges, directed=False)
    families = t.key.str[:14].groupby(labs).transform("min")
    if len(set(labs)) != families.nunique():
        raise ValueError("Duplicated family labels")
    return families, chem


def inventory(x):
    a = x[x.reason == "include"].copy()
    a["unchanged"] = a["mode"].eq("original")
    z = a.sort_values(
        ["key", "unchanged", "row", "column"], ascending=[True, False, True, True]
    )
    t = (
        z.drop_duplicates("key")[["key", "smiles", "used", "cid"]]
        .rename(columns={"used": "name"})
        .reset_index(drop=True)
    )
    counts = z.groupby("key").agg(
        names=("query", "nunique"),
        positions=("query", "size"),
        unchanged=("unchanged", "all"),
        modified=("form_changed", "any"),
        plates=("plate", "nunique"),
    )
    t = t.join(counts, on="key", validate="one_to_one")
    source = s.read(s.WIDE / "compounds.csv")
    v = source[source.test][["key", "smiles", "name"]].reset_index(drop=True)
    source_keys = set(v.key)
    all_keys = (
        pd.concat([v, t[["key", "smiles", "name"]]], ignore_index=True)
        .drop_duplicates("key")
        .sort_values("key")
        .reset_index(drop=True)
    )
    all_keys["family"], chem = groups(all_keys)
    all_keys["train"] = all_keys.key.isin(source_keys)
    if all_keys.train.sum() != 79:
        raise ValueError("Source count")
    fam = set(all_keys.family[all_keys.train])
    t = t.join(all_keys.set_index("key").family, on="key", validate="one_to_one")
    t["status"] = np.select(
        [t.key.isin(source_keys), t.family.isin(fam)],
        ["identical", "related"],
        default="new",
    )
    t["um"] = 2.5
    t["cid"] = t.cid.astype(int)
    t["nearest"] = chem[:, all_keys.train].max(1)[all_keys.key.isin(t.key)]
    if (t.status.eq("new") & t.nearest.ge(0.5)).any():
        raise ValueError("Seen structure")
    if t.isna().any().any() or set(all_keys.key) != set(t.key) | source_keys:
        raise ValueError("Identity coverage")
    return t, all_keys


def manifest():
    files = [
        s.HERE / k
        for k in [
            "OSTEOBLAST_PLAN.md",
            "osteoblast_lookups.py",
            "osteoblast_names.py",
            "osteoblast_data.py",
        ]
    ]
    files += [
        s.OUT / "inputs.json",
        s.WIDE / "compounds.csv",
        s.LUNG / "morphology/kernels.py",
        s.WIDE / "roster.py",
    ]
    files += [
        ROOT / k
        for k in (RAW, "mapping.csv", "parents.csv", "families.csv", "inventory.csv")
    ]
    return {
        "plan": PLAN,
        "supplement": look.VERSION,
        "rdkit": rdBase.rdkitVersion,
        "files": {k.name: s.stamp(k) for k in files},
    }


def frozen():
    if json.loads((ROOT / "inputs.json").read_text()) != manifest():
        raise ValueError("Changed inputs")
    t = s.table(ROOT / "parents.csv")
    return t[t.status.eq("new")].copy().reset_index(drop=True)


def run(folder, with_cache, check):
    import gzip

    x = look.extract(look.sheet(folder))
    if with_cache:
        lookup = cache(folder, x)
        s.save(ROOT / RAW, lookup, check)
    else:
        with gzip.open(ROOT / RAW, "rt") as f:
            lookup = json.load(f)
    mapping = link(x, lookup)
    t, all_keys = inventory(mapping)
    counts = (
        t.groupby("status")
        .agg(
            parents=("key", "size"),
            families=("family", "nunique"),
            unchanged=("unchanged", "sum"),
            positions=("positions", "sum"),
            modified=("modified", "sum"),
        )
        .reset_index()
    )
    for k, v in [
        ("mapping.csv", mapping),
        ("parents.csv", t),
        ("families.csv", all_keys),
        ("inventory.csv", counts),
    ]:
        s.save(ROOT / k, v, check)
    s.save(ROOT / "inputs.json", manifest(), check)
    print(counts.to_dict("records"), len(frozen()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    p.add_argument("--cache", action="store_true")
    a = p.parse_args()
    run(a.folder, a.cache, a.check)
