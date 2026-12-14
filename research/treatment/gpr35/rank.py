"""Predict from historical EC50 records and freeze all rankings without test outcomes."""

import argparse
import functools
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import Descriptors, rdFingerprintGenerator
from scipy.linalg import solve
from scipy.sparse.csgraph import connected_components

from records import HERE, compound_rows, library, registry, training

GEN = rdFingerprintGenerator.GetMorganGenerator(
    radius=2, fpSize=2048, includeChirality=True
)
RULES = ("neighbor", "acids", "ridge")
SIZES = {"dose": 5, "library": 10, "catalog": 5}
ACIDS = [
    Chem.MolFromSmarts(x)
    for x in (
        "[CX3](=O)[O;H1,-1]",
        "[SX4](=O)(=O)[O;H1,-1]",
        "[PX4](=O)[O;H1,-1]",
        "[nH]1nnnc1",
        "[nH]1nncn1",
    )
]


@functools.cache
def mol(s):
    m = Chem.MolFromSmiles(s)
    if m is None:
        raise ValueError("Invalid standardized SMILES")
    return m


def acid_groups(smiles):
    # Count each acidic center once. Overlapping tetrazole matches share a ring.
    centers = set()
    for rule in ACIDS:
        centers.update(match[0] for match in mol(smiles).GetSubstructMatches(rule))
    return len(centers)


@functools.cache
def fp(smiles):
    return GEN.GetFingerprint(mol(smiles))


def kernel(a, b):
    anchors = [fp(s) for s in b.parent]
    return np.asarray(
        [DataStructs.BulkTanimotoSimilarity(fp(s), anchors) for s in a.parent]
    )


def features(tr, query):
    assert query.key.is_unique and tr.key.is_unique
    y = tr.pEC50.to_numpy()
    w = solve(kernel(tr, tr) + np.eye(len(y)), y - y.mean(), assume_a="pos")
    sim = kernel(query, tr)
    anchors = tr.anchor.to_numpy()
    strong = sim[:, anchors]
    q = query[["key", "name", "parent", "molecule_chembl_id"]].copy()
    q["nearest_training"] = tr.key.to_numpy()[sim.argmax(axis=1)]
    q["similarity"] = sim.max(axis=1)
    q["closest_anchor"] = tr.loc[anchors, "key"].to_numpy()[strong.argmax(axis=1)]
    q["neighbor"] = strong.max(axis=1)
    q["ridge"] = sim @ w + y.mean()
    q["acids"] = q.parent.map(acid_groups)
    q["mass"] = q.parent.map(lambda s: Descriptors.MolWt(mol(s)))
    assert np.isfinite(q[["mass", "ridge", "neighbor", "acids"]]).all().all()
    return q


def ranked(q, split):
    frames = []
    for far in [False, True] if split != "catalog" else [False]:
        pool = q[q.similarity.lt(0.6)].copy() if far else q.copy()
        if not len(pool):
            continue
        pool = pool.sort_values("key").reset_index(drop=True)
        _, clusters = connected_components(kernel(pool, pool) >= 0.6, directed=False)
        pool["cluster"] = clusters
        k = SIZES[split]
        for rule in RULES:
            tie = ["mass", "key"] if rule == "acids" else ["key"]
            order = pool.sort_values(
                [rule, *tie], ascending=[False] + [True] * len(tie)
            ).copy()
            order["rank"] = np.arange(1, len(order) + 1)
            order["selected"] = order["rank"].le(k)
            order["score"] = order[rule]
            order["rule"] = rule
            order["far"] = far
            order["split"] = split
            frames.append(
                order[
                    [
                        "split",
                        "far",
                        "rule",
                        "rank",
                        "selected",
                        "key",
                        "name",
                        "score",
                        "cluster",
                    ]
                ]
            )
    return pd.concat(frames, ignore_index=True)


def build(path):
    meta = registry(path)
    tr = training(path, meta)
    drugs = library(meta)
    raw = (
        drugs[drugs.exclusion.eq("eligible")]
        .drop_duplicates("key")
        .sort_values("key")
        .copy()
    )
    full = drugs.dropna(subset=["key"]).drop_duplicates("key")
    catalogs = features(tr, full)
    features_by_split = []
    rankings = []
    for split in SIZES:
        if split == "catalog":
            frame = catalogs[catalogs.key.isin(raw.key)].copy()
            assert len(frame) == len(raw)
        else:
            test = meta[meta.split.eq(split) & meta.status.eq("eligible")]
            query = compound_rows(test)
            frame = features(tr, query)
        assert set(frame.key).isdisjoint(tr.key)
        print(split, len(frame), int(frame.similarity.lt(0.6).sum()), flush=True)
        features_by_split.append(frame.assign(split=split))
        rankings.append(ranked(frame, split))
    table = pd.concat(rankings, ignore_index=True)
    chosen = table[table.selected].reset_index(drop=True)
    # Include all catalogue rows, including aliases and structures rejected in standardization.
    scored = drugs[["id", "key", "name", "exclusion"]].merge(
        catalogs.drop(columns=["name", "parent", "molecule_chembl_id"]),
        on="key",
        how="left",
        validate="many_to_one",
    )
    counts = meta.groupby(["split", "status"], as_index=False).agg(
        records=("activity_id", "size"), parents=("key", "nunique")
    )
    return {
        "registry": meta[
            [
                "activity_id",
                "document_chembl_id",
                "assay_chembl_id",
                "key",
                "split",
                "status",
            ]
        ],
        "coverage": counts,
        "training": tr,
        "catalog": scored,
        "scores": pd.concat(features_by_split, ignore_index=True),
        "ranking": table,
        "picks": chosen,
    }


def save(tables, write):
    for key, frame in tables.items():
        path = HERE / (key + ".csv")
        if write:
            frame.to_csv(path, index=False, float_format="%.12g")
        else:
            pd.testing.assert_frame_equal(
                frame,
                pd.read_csv(path, keep_default_na=False, na_values=[""]),
                check_dtype=False,
                atol=1e-7,
                rtol=1e-7,
            )
        print(key, len(frame))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    save(build(args.file), args.write)
