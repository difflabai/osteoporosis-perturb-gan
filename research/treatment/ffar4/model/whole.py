"""Negative disease or maturation directions on each reconstructed RNA panel."""

import hashlib
import io

import numpy as np
import pandas as pd

METHODS = {
    "v17": "conditional",
    "separate": "separate",
    "direct": "direct",
    "empirical": "empirical",
}
SHAPES = {"osteoclast": (19482, 12), "basal": (23623, 16)}
DIGESTS = {
    "osteoclast": "c1df3ee0bc60f25d179d0fe798dd1d08698d9581f96eef0b5e09637eb96e085b",
    "basal": "7a3e3954173b98138df8843874dd90da09a296bc4e4e206cb984dfff01734db9",
}


def build(task, frame, profiles):
    if task == "osteoclast":
        if set(profiles) != {"day9", "oc_like"}:
            raise ValueError("Unexpected osteoclast profile")
        lookup = {p: ["fold" + str(i) for i in range(3)] for p in profiles}
    else:
        if task != "basal" or set(profiles) != {"pair" + str(i) for i in range(4)}:
            raise ValueError("Unexpected basal profile")
        lookup = {p: [p] for p in profiles}
    expected = {
        f"{k}-{m}" for group in lookup.values() for k in group for m in METHODS.values()
    }
    if (
        not frame.index.is_unique
        or not frame.columns.is_unique
        or set(frame) != expected
        or not np.isfinite(frame.to_numpy()).all()
    ):
        raise ValueError("Incomplete RNA axes")
    out = {}
    for p, keys in lookup.items():
        out[p] = {
            "whole_" + model: -frame[[f"{k}-{m}" for k in keys]].mean(axis=1)
            for model, m in METHODS.items()
        }
        for v in out[p].values():
            if not np.isfinite(v).all() or np.linalg.norm(v) == 0:
                raise ValueError("Invalid reconstructed direction")
    return out


def source(dest):
    return dest.parents[1] / "current_v17/recon_vectors.csv.gz"


def add(task, dest, refs):
    b = source(dest).read_bytes()
    if hashlib.sha256(b).hexdigest() != DIGESTS[task]:
        raise ValueError("Unrecognized full RNA input")
    frame = pd.read_csv(io.BytesIO(b), compression="gzip", index_col="gene")
    assert frame.shape == SHAPES[task]
    rows = build(task, frame, refs)
    assert all(set(refs[p]).isdisjoint(rows[p]) for p in rows)
    return {p: {**refs[p], **rows[p]} for p in refs}
