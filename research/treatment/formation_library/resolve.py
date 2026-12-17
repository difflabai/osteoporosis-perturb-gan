"""Resolve the complete library uniformly, preserving ambiguity and parent forms."""

import argparse
import os
import re
import sqlite3
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

from library import ROOT, emit, read

CODE = Path(os.environ["LUNG"]) / "research/treatment"
sys.path[:0] = [str(CODE / "lincs"), str(ROOT / "wider_tests")]
import catalogue
from roster import chemistry

GREEK = {
    "α": "alpha",
    "β": "beta",
    "γ": "gamma",
    "δ": "delta",
    "ε": "epsilon",
    "κ": "kappa",
    "ω": "omega",
    "μ": "mu",
    "′": "'",
    "’": "'",
    "−": "-",
    "–": "-",
    "‐": "-",
    "‑": "-",
}
SALT = r"\s+(?:(?:mono|di|tri|tetra|hemi|bis)?(?:hydrochloride|hydrobromide|hydroiodide|hydrate|mesylate|methanesulfonate|sulfate|sulphate|phosphate|tartrate|fumarate|hydrogen maleate|maleate|succinate|besylate|malate|hydrochloride salt|citrate|sodium salt|potassium salt|lithium salt|ammonium salt|magnesium salt|calcium salt|sodium|potassium|disodium|hcl|hbr|oxalate|bitartrate|tosylate))$"


def label(s):
    return re.sub(
        r"\s+",
        " ",
        unicodedata.normalize("NFKC", s).casefold().translate(str.maketrans(GREEK)),
    ).strip()


def loose(s):
    v = label(s)
    while True:
        w = re.sub(SALT, "", v)
        if w == v:
            break
        v = w
    v = re.sub(r"^([a-z]{1,7})\s*-?\s*(?=[0-9])", r"\1", v)
    return re.sub(r"\s+", "", v)


def verify(smiles, key):
    m = Chem.MolFromSmiles(smiles)
    if (
        m is None
        or Chem.MolToInchiKey(m) != key
        or "." in smiles
        or not re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", key)
    ):
        return ""
    return Chem.MolToSmiles(m)


def subset(data, file):
    # Keep only aliases touching a source label, including competing parents.
    forms = {loose(v) for v in list(data.name) + list(data.alias) if v}
    db = sqlite3.connect(file.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    result = []
    with db:
        query = "select molregno,pref_name from molecule_dictionary where pref_name is not null union all select molregno,synonyms from molecule_synonyms"
        entries = [(k, s) for k, s in db.execute(query) if s and loose(s) in forms]
        for mid, s in sorted(set(entries)):
            item = db.execute(
                "select d.chembl_id,cs.standard_inchi_key,cs.canonical_smiles from molecule_hierarchy h join compound_structures cs on h.parent_molregno=cs.molregno join molecule_dictionary d on d.molregno=h.parent_molregno where h.molregno=?",
                (mid,),
            ).fetchone()
            if item:
                result.append(["ChEMBL 37", item[0], s, item[1], item[2]])
    db.close()
    lib = catalogue.library().set_index("pert_id")
    table = catalogue.read("compoundinfo_beta.txt")
    for row in table.itertuples():
        if row.pert_id not in lib.index:
            continue
        for s in [row.cmap_name, row.compound_aliases]:
            if not s or loose(s) not in forms:
                continue
            m = Chem.MolFromSmiles(row.canonical_smiles)
            if m is None:
                continue
            parent = rdMolStandardize.Uncharger().uncharge(
                rdMolStandardize.FragmentParent(m)
            )
            result.append(
                [
                    "LINCS",
                    row.pert_id,
                    s,
                    lib.at[row.pert_id, "key"],
                    Chem.MolToSmiles(parent),
                ]
            )
    for root, name in [
        (CODE, "COPD"),
        (ROOT, "Bone"),
        (Path(os.environ["NEURON"]) / "research/treatment", "Neuron"),
    ]:
        for path in [
            "wider_tests/compounds.csv",
            "cell_state/drugs.csv",
            "mechanisms/panel.csv",
        ]:
            t = read(root / path)
            for row in t.itertuples():
                if loose(row.name) not in forms:
                    continue
                if path.startswith("mechanisms"):
                    k, s = row.inchikey, row.parent
                else:
                    k, s = row.key, row.smiles
                result.append([name + " " + path.split("/")[0], k, row.name, k, s])
    return (
        pd.DataFrame(result, columns=["origin", "registry", "alias", "key", "smiles"])
        .sort_values(["origin", "registry", "alias", "key", "smiles"])
        .drop_duplicates()
        .reset_index(drop=True)
    )


def resolve(data, sources):
    f = sources.copy()
    f["canonical"] = [verify(r.smiles, r.key) for r in f.itertuples()]
    first = defaultdict(set)
    second = defaultdict(set)
    valid = {}
    for r in f.itertuples():
        if r.canonical:
            valid.setdefault(r.key, r.canonical)
        first[label(r.alias)].add(r.key)
        second[loose(r.alias)].add(r.key)
    out = []
    for r in data.itertuples():
        direct = set()
        broader = set()
        for s in (r.name, r.alias):
            if not s:
                continue
            direct |= first[label(s)]
            broader |= second[loose(s)]
        # Do not override a uniquely spelled name with an ambiguous chemical alias.
        use = direct or broader
        key = next(iter(use)) if len(use) == 1 else ""
        status = "unresolved"
        if key:
            if key not in valid:
                status = "structure conflict"
            else:
                status = "exact" if direct else "normalized"
        elif len(use) > 1:
            status = "ambiguous"
        if status in ("exact", "normalized"):
            for s in (r.name, r.alias):
                if s and second[loose(s)] and key not in second[loose(s)]:
                    status = "names disagree"
        ok = status in ("exact", "normalized")
        out.append(
            {
                "location": r.location,
                "status": status,
                "key": key if ok else "",
                "verified_smiles": valid[key] if ok else "",
                "exact_keys": "|".join(sorted(direct)),
                "possible_keys": "|".join(sorted(broader)),
            }
        )
    return data.merge(pd.DataFrame(out), on="location", validate="1:1")


def unique(t):
    eligible = t[t.key.ne("")].copy()
    eligible["exact"] = eligible.status.eq("exact")
    x = (
        eligible.groupby("key", sort=True)
        .agg(
            name=("name", "first"),
            smiles=("verified_smiles", "first"),
            code=("location", "|".join),
            exact=("exact", "all"),
            positions=("location", "size"),
        )
        .reset_index()
    )
    x["um"] = 10
    x["test"] = True
    a = read("../wider_tests/compounds.csv")
    tr = a[~a.test].copy()
    old = read("../wider_tests/identity.csv")
    strict = old.loc[~old.strict, "key"]
    x["previous"] = x.key.isin(a.key)
    y = (
        pd.concat([x[["key", "smiles"]], a[["key", "smiles"]]])
        .drop_duplicates("key")
        .sort_values("key", ignore_index=True)
    )
    y["family"] = chemistry(y)[1]
    x["family"] = x.key.map(y.set_index("key").family)
    x["old_family"] = x.family.isin(y.loc[y.key.isin(a.key), "family"])
    x["training_parent"] = x.key.isin(tr.key)
    links = read("../extended/enrolled.csv").set_index("inchikey")
    x["external_id"] = x.key.map(links.key).fillna("")
    x["listed"] = x.key.map(links.group).isin(["added", "original"])
    pk = read("../parent_levels/current.csv").set_index("key")
    x["hold"] = x.key.isin(strict) | x.external_id.map(pk.gap).eq("identity")
    return x


def prepare(db=None, check=False):
    RDLogger.DisableLog("rdApp.*")
    data = read("library.csv")
    if db:
        source = subset(data, db)
        emit("dictionary.csv.gz", source, check)
    else:
        source = read("dictionary.csv.gz")
    t = resolve(data, source)
    emit("mapping.csv", t, check)
    x = unique(t)
    emit("compounds.csv", x, check)
    print(
        t.status.value_counts().to_dict(),
        len(x),
        x[["listed", "exact", "previous", "training_parent", "old_family", "hold"]]
        .sum()
        .to_dict(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--db", type=Path)
    p.add_argument("--check", action="store_true")
    prepare(**vars(p.parse_args()))
