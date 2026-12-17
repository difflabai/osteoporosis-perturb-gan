"""Confirm form and stereochemistry separately. Never transfer an estimate by name."""

import argparse
import re

import pandas as pd
from rdkit import Chem, RDLogger
from rdkit.Chem.MolStandardize import rdMolStandardize

from library import emit, read
from resolve import unique


def parent(smiles, inchikey):
    m = Chem.MolFromSmiles(smiles)
    if m is None or not m.GetNumAtoms() or Chem.MolToInchiKey(m) != inchikey:
        return "", ""
    frags = Chem.GetMolFrags(m, asMols=True)
    if len(frags) > 1:
        organic = [f for f in frags if any(a.GetAtomicNum() == 6 for a in f.GetAtoms())]
        if not organic:
            return "", ""
        if len(organic) > 1:
            # No decision between multiple plausible active ingredients.
            organic = [
                f
                for f in organic
                if sum(a.GetAtomicNum() == 6 for a in f.GetAtoms()) >= 4
            ]
            if len(organic) != 1:
                return "", ""
        m = organic[0]
    m = rdMolStandardize.Uncharger().uncharge(m)
    k = Chem.MolToInchiKey(m)
    s = Chem.MolToSmiles(m)
    if not k or k != Chem.MolToInchiKey(Chem.MolFromSmiles(s)):
        return "", ""
    return k, s


def stereo(label, smiles):
    # Reject a signed isomer represented only by a racemate, or conversely.
    if not smiles:
        return False
    m = Chem.MolFromSmiles(smiles)
    centers = Chem.FindMolChiralCenters(
        Chem.Mol(m), includeUnassigned=True, useLegacyImplementation=False
    )
    specified = any(c != "?" for i, c in centers)
    # Compare explicit labels only when their meaning is unambiguous.
    # L-123 and D-609 are catalogue codes. Ring cis/trans is distinct from E/Z.
    config = re.match(r"^\(([RS])\)", label)
    if config and (not specified or (len(centers) == 1 and centers[0][1] != config[1])):
        return False
    if re.match(r"^[LD]-(?!\d)", label) and not specified:
        return False
    bonds = [
        b.GetStereo()
        for b in m.GetBonds()
        if b.GetStereo() != Chem.BondStereo.STEREONONE
    ]
    if len(bonds) == 1:
        if (
            re.match(r"^(?:cis-|\(Z\))", label, re.IGNORECASE)
            and bonds[0] == Chem.BondStereo.STEREOE
        ):
            return False
        if (
            re.match(r"^(?:trans-|\(E\))", label, re.IGNORECASE)
            and bonds[0] == Chem.BondStereo.STEREOZ
        ):
            return False
    if re.search(r"^\s*\((?:\+|−|-)\)", label) and not specified:
        return False
    return not (
        re.search(r"^\s*(?:\(±\)|\(\+/-\)|DL-)", label, re.IGNORECASE) and specified
    )


def match(a, pub):
    converted = {}
    for r in pub.itertuples():
        if not r.smiles:
            continue
        k, s = parent(r.smiles, r.inchi)
        converted[r.cid] = (k, s)
    rows = []
    by = dict(list(pub.groupby("name", sort=False)))
    for r in a.itertuples():
        group = by[r.name]
        ids = [x for x in group.cid if x]
        resolved = [converted[x] for x in ids]
        keys = {k for k, s in resolved if k}
        key = ""
        sm = ""
        one = r.key
        strict = False
        if len(keys) > 1 or len(resolved) != sum(bool(k) for k, s in resolved):
            status = "ambiguous PubChem"
        elif one and keys and one not in keys:
            status = "conflict"
        elif (
            keys
            and not one
            and r.status in {"ambiguous", "names disagree", "structure conflict"}
        ):
            status = "dictionary dispute"
        elif one or keys:
            key = one or resolved[0][0]
            sm = r.verified_smiles if one else resolved[0][1]
            strict = bool(one and keys)
            status = (
                "agreement" if strict else "dictionary only" if one else "PubChem only"
            )
            if not stereo(r.name, sm):
                key, sm = "", ""
                status = "stereochemistry"
                strict = False
        else:
            status = "not linked"
        rows.append(
            {
                "location": r.location,
                "name": r.name,
                "source_status": r.status,
                "dictionary": one,
                "pubchem": "|".join(sorted(keys)),
                "cids": "|".join(map(str, ids)),
                "key": key,
                "verified_smiles": sm,
                "status": status,
                "two_sources": strict,
                "exact": bool(one and r.status == "exact"),
                "code": group.status.iloc[0],
            }
        )
    return pd.DataFrame(rows)


def assemble(t):
    q = t.copy()
    q["status"] = q.exact.map({True: "exact", False: "normalized"})
    x = unique(q)
    for col in ["two_sources", "exact"]:
        x[col] = x.key.map(t[t.key.ne("")].groupby("key")[col].all())
    x["first_pass"] = x.key.isin(set(t.dictionary) - {""})
    x["primary"] = True
    # Keep rejected identities in a separate dictionary-only sensitivity.
    base = unique(read("mapping.csv"))
    extra = base[~base.key.isin(x.key)].copy()
    extra["primary"] = False
    extra["two_sources"] = False
    extra["first_pass"] = True
    merged = pd.concat([x, extra]).sort_values("key").reset_index(drop=True)
    pk = read("../parent_levels/current.csv").set_index("key")
    merged["hold"] = merged.hold | merged.external_id.map(pk.gap).isin(
        ["identity", "material"]
    )
    merged["verified"] = (
        merged.primary & merged.listed & merged.two_sources & ~merged.hold
    )
    return merged


def run(check=False):
    RDLogger.DisableLog("rdApp.*")
    a = read("mapping.csv")
    u = read("pubchem.csv.gz", dtype={"cid": str})
    if set(u.name) != set(a.name):
        raise ValueError("Missing query")
    t = match(a, u)
    emit("verified.csv", t, check)
    x = assemble(t)
    emit("compounds.csv", x, check)
    print("locations", t.status.value_counts().to_dict())
    print(
        "parents",
        len(x),
        x[
            [
                "primary",
                "listed",
                "verified",
                "two_sources",
                "first_pass",
                "hold",
                "exact",
            ]
        ]
        .sum()
        .to_dict(),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
