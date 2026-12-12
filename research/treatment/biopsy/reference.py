"""Recover the mature osteoclast reference from frozen ALZ Unified v17 fits."""

import argparse
import gzip
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

HERE = Path(__file__).resolve().parent
CORE = HERE.parent / "current_v17"
sys.path.insert(0, str(CORE))
from reconstruct import coefficient, configuration, estimates, setups

PRIMARY = "separate 3000"
SIMPLE = ["direct", "empirical", "resorption", "SPP1"]
RESORPTION = [
    "CTSK",
    "CALCR",
    "SIGLEC15",
    "ACP5",
    "DCSTAMP",
    "OCSTAMP",
    "TNFRSF11A",
    "MMP9",
]
FORMATION = ["COL1A1", "SPARC", "SP7", "SPP1", "BGLAP", "IBSP", "ALPL", "GJA1"]
SINGLE = [
    "SPP1",
    "CTSK",
    "ACP5",
    "FDPS",
    "TNFRSF11A",
    "TNFSF11",
    "TNFRSF11B",
    "DPP4",
    "ESR1",
    "ALPL",
]
PREVIOUS = "c1df3ee0bc60f25d179d0fe798dd1d08698d9581f96eef0b5e09637eb96e085b"


def save(name, frame, write):
    path = HERE / name
    blob = frame.to_csv(index=False, lineterminator="\n", float_format="%.17g").encode()
    compact = name.endswith(".gz")
    if write:
        path.write_bytes(gzip.compress(blob, mtime=0) if compact else blob)
    elif (gzip.decompress(path.read_bytes()) if compact else path.read_bytes()) != blob:
        raise ValueError(name + " differs")


def directions(folder, write):
    torch.set_num_threads(1)
    cfg = configuration()
    prev = CORE / "recon_vectors.csv.gz"
    if hashlib.sha256(prev.read_bytes()).hexdigest() != PREVIOUS:
        raise ValueError("Previous final predictions changed")
    saved = pd.read_csv(prev, index_col="gene", keep_default_na=False)
    collected = {}
    checks = []
    seen = set()
    for s, x, z, mask, idx in setups(folder):
        if seen.intersection(s.test) or not x.columns.equals(saved.index):
            raise ValueError("Invalid held donors or gene order")
        seen.update(s.test)
        np.testing.assert_allclose(s.coord, z[idx], rtol=1e-5, atol=1e-5)
        values = x.to_numpy(float)
        beta = coefficient(z[mask], values[mask])
        for k, step, v, _ in estimates(s, beta, values[idx]):
            if k not in ("direct", "empirical", "conditional", "separate"):
                continue
            if step in (0, 3000):
                np.testing.assert_allclose(
                    v, saved[s.name + "-" + k], rtol=1e-8, atol=1e-10
                )
            name = k + (f" {step}" if step else "")
            collected.setdefault(name, []).append(v)
            checks.append(
                {
                    "fold": s.name,
                    "training_donors": len(s.train),
                    "held_donors": len(s.test),
                    "vector": name,
                    "norm": np.linalg.norm(v),
                    "release": cfg["release"],
                    "training": s.signature(),
                }
            )
    if (
        len(collected) != 8
        or len(seen) != 8
        or any(len(v) != 3 for v in collected.values())
    ):
        raise ValueError("Insufficient folds")
    frame = pd.DataFrame(
        {k: np.mean(v, axis=0) for k, v in collected.items()}, index=saved.index
    )
    if not np.isfinite(frame.to_numpy()).all() or not frame.index.is_unique:
        raise ValueError("Invalid prediction")
    save("vectors.csv.gz", frame.reset_index(), write)
    save("checks.csv", pd.DataFrame(checks), write)
    print(frame.loc[["CTSK", "SPP1", "FDPS", "ALPL"]].round(5).to_string())
    print(frame.shape, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    directions(args.folder, args.write)
