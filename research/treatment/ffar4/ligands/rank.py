"""Fit both human receptor models without using the later assays' response fields."""

import argparse
import functools
import gzip
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem.MolStandardize import rdMolStandardize as std
from rdkit.Chem.rdFingerprintGenerator import GetMorganGenerator
from scipy.linalg import solve
from scipy.sparse.csgraph import connected_components

from records import T1, T4, assay, digest, names, source

HERE = Path(__file__).resolve().parent
PAIRS = {
    "mass": ("CHEMBL4704712", "CHEMBL4704714"),
    "phosphate": ("CHEMBL5240302", "CHEMBL5240300"),
    "calcium": ("CHEMBL5737889",),
}
RULES = ("tug", "knn", "ridge")
UNC = std.Uncharger()
GEN = GetMorganGenerator(radius=2, fpSize=2048, includeChirality=True)


def record(name, df, write, compress=False):
    dest = HERE / (name + ".csv" + (".gz" if compress else ""))
    content = df.to_csv(index=False, float_format="%.10g").encode()
    if write:
        dest.write_bytes(gzip.compress(content, mtime=0) if compress else content)
    else:
        raw = dest.read_bytes()
        assert (gzip.decompress(raw) if compress else raw) == content, name


@functools.cache
def parent(smiles):
    if not smiles:
        return None, None
    with rdBase.BlockLogs():
        m = Chem.MolFromSmiles(smiles)
        if m is None:
            return None, None
        m = UNC.uncharge(std.FragmentParent(m))
        Chem.SanitizeMol(m)
        return Chem.MolToInchiKey(m)[:14], Chem.MolToSmiles(m)


def registered(raw):
    rows = []
    for r in raw:
        assert r["standard_units"] == "nM" and r["standard_type"] == "EC50"
        key, smi = parent(r["canonical_smiles"])
        if not key:
            continue
        text = r["assay_description"].lower()
        usable = not (
            r["potential_duplicate"]
            or r["data_validity_comment"]
            or r["assay_variant_accession"]
            or "antagon" in text
            or "mutant" in text
        )
        row = {
            "key": key,
            "smiles": smi,
            "paper": r["document_chembl_id"],
            "id": r["molecule_chembl_id"],
            "assay": r["assay_chembl_id"],
            "target": r["target_chembl_id"],
            "year": int(r["document_year"]),
            "record": r["activity_id"],
            "eligible": usable,
        }
        if "standard_value" in r:
            row.update(
                nM=float(r["standard_value"]) if r["standard_value"] else np.nan,
                relation=r["standard_relation"],
            )
        rows.append(row)
    return pd.DataFrame(rows)


def panel(folder):
    rows = []
    for name, r in names(folder):
        key, smi = parent(r["SMILES"])
        assert Chem.MolToInchiKey(Chem.MolFromSmiles(smi)) == r["InChIKey"]
        rows.append({"name": name, "key": key, "smiles": smi, "cid": r["CID"]})
    refs = pd.DataFrame(rows)
    assert refs.key.is_unique
    return refs


def training(old):
    exact = old.loc[old.eligible & old.relation.eq("=") & old.nM.gt(0)].copy()
    assert exact.year.max() == 2019
    exact["log_nM"] = np.log10(exact.nM)
    median = (
        exact.groupby(["target", "key", "paper"])
        .log_nM.median()
        .groupby(level=[0, 1])
        .median()
    )
    rep = exact.sort_values(["smiles", "id"]).drop_duplicates(["target", "key"])
    return (
        rep[["target", "key", "id", "smiles"]]
        .merge(median.reset_index(), validate="1:1")
        .sort_values(["target", "key"])
    )


@functools.cache
def fp(m):
    return GEN.GetFingerprint(Chem.MolFromSmiles(m))


def similarity(x, y):
    b = [fp(m) for m in y]
    return np.vstack([DataStructs.BulkTanimotoSimilarity(fp(m), b) for m in x])


def candidates(meta, refs):
    prior = set(meta.loc[meta.year <= 2019, "key"]) | set(refs.key)
    retain = []
    counts = []
    for study, assays in PAIRS.items():
        df = meta.loc[meta.assay.isin(assays) & meta.eligible]
        assert df.year.min() >= 2020
        avail = set.intersection(*(set(df[df.assay.eq(a)].key) for a in assays))
        pick = df.loc[df.key.isin(avail - prior) & df.assay.eq(assays[0])]
        assert pick.target.eq(T4).all()
        c = (
            pick.sort_values(["key", "smiles", "id"])
            .drop_duplicates("key")[["key", "id", "smiles"]]
            .copy()
        )
        assert len(c) >= 5
        mat = similarity(c.smiles, c.smiles)
        count, c["cluster"] = connected_components(mat >= 0.6, directed=False)
        counts.append(
            {
                "study": study,
                "common": len(avail),
                "eligible": len(c),
                "components": count,
            }
        )
        retain.append(c.assign(study=study))
    return pd.concat(retain, ignore_index=True), pd.DataFrame(counts)


def predict(gram, cross, y, idx):
    ids = np.sort(np.asarray(idx))
    mat = gram[np.ix_(ids, ids)]
    test = cross[:, ids]
    y = y[ids]
    near = np.argsort(-test, axis=1, kind="stable")[:, :3]
    beta = solve(mat + 0.3 * np.eye(len(ids)), y - y.mean(), assume_a="pos")
    return y[near].mean(1), y.mean() + test @ beta


def predictions(train, test, refs):
    set_labels = ["full"] + [f"{k}-{seed}" for seed in range(5) for k in (25, 50)]
    tables = {key: test[["study", "key"]].copy() for key in set_labels}
    anchor = refs.loc[refs.name.eq("TUG-891"), "smiles"]
    assert len(anchor) == 1
    sim = similarity(test.smiles, anchor).ravel()
    for target, suffix in ((T4, "4"), (T1, "1")):
        tr = train[train.target.eq(target)]
        assert not set(tr.key) & set(test.key)
        gram = similarity(tr.smiles, tr.smiles)
        cross = similarity(test.smiles, tr.smiles)
        n = len(tr)
        ix = {"full": np.arange(n)}
        # At a given receptor retain the same quarter inside the half for each seed.
        for seed in range(5):
            perm = np.random.default_rng(1286 + seed).permutation(n)
            for k in (25, 50):
                ix[f"{k}-{seed}"] = perm[: n * k // 100]
        for label, ids in ix.items():
            tab = tables[label]
            tab["n" + suffix] = len(ids)
            tab["near" + suffix] = cross[:, ids].max(axis=1)
            tab["knn" + suffix], tab["ridge" + suffix] = predict(
                gram, cross, tr.log_nM.values, ids
            )
    for lab, d in tables.items():
        d["fit"] = lab
        d["tug"] = sim
        for r in ["knn", "ridge"]:
            four = np.log10(300.0) - d[r + "4"]
            d[r] = np.where(
                d.study.eq("calcium"),
                four,
                np.minimum(four, d[r + "1"] - np.log10(3000.0)),
            )
        for r in RULES:
            d[r + "_rank"] = (
                d.groupby("study")[r].rank(ascending=False, method="first").astype(int)
            )
    return pd.concat(tables.values(), ignore_index=True)


def main(folder, write):
    raw = [q for t in (T4, T1) for q in assay(folder, t, "meta")]
    assert all("standard_value" not in q and "standard_relation" not in q for q in raw)
    refs = panel(folder)
    meta = registered(raw)
    old = source(folder, "train")
    fit = training(registered(old))
    test, cov = candidates(meta, refs)
    print(cov.to_string(index=False))
    print(fit.target.value_counts())
    out = predictions(fit, test, refs)
    full = out[out.fit.eq("full")]
    picks = []
    for study, d in full.groupby("study"):
        for rule in RULES:
            k = d.nsmallest(5, rule + "_rank").merge(
                test, on=["key", "study"], validate="1:1"
            )
            picks.append(
                k[["study", "key", "id", "cluster"]].assign(
                    rule=rule, slot=np.arange(1, 6)
                )
            )
    picked = pd.concat(picks, ignore_index=True)
    print(picked.groupby(["study", "rule"]).cluster.nunique())
    checks = pd.DataFrame(
        [
            {
                "metadata": digest(raw),
                "through_2019": digest(old),
                "records": len(meta),
                "training_source": len(old),
                "tests": len(test),
            }
        ]
    )
    for key, frame in [
        ("hashes", checks),
        ("references", refs),
        ("coverage", cov),
        ("candidates", test),
        ("picks", picked),
        ("predictions", full),
    ]:
        record(key, frame, write)
    record("training", fit, write, True)
    record("curve_predictions", out, write, True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.folder, args.write)
