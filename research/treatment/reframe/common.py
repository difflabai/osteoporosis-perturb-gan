"""Fixed columns and complete identity checks for the THP-1 reanalysis."""

import gzip
import hashlib
import json
import os
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = Path(os.environ.get("GX", "."))
OLD = json.loads((ROOT / "extended/summary.json").read_text())["threshold"]
DRUGS = "drug_metadata.parquet"
N = 12377
KEY = ["key", "name", "family", "role", "order", "fold", "group"]
MODEL = "ParticleGAN"
SHIFT = "ParticleGAN around examples"
SWAP = "Measured substitute"
K = 10
SEEDS = (22, 251)
MODS = [
    "PC3",
    "MCF7",
    "Other cells",
    "Other cells generated",
    "RNA model",
    "RNA strength",
    "PRISM model",
    "Three neighbors",
    "Fingerprint",
    "ChemBERTa",
    "Assay networks",
    "CellGemma drug",
    "CellGemma measured",
    "Combined measured",
    "CellGemma generated",
    "Combined",
]


def read(path, **kw):
    return pd.read_csv(
        path,
        low_memory=False,
        float_precision="round_trip",
        keep_default_na=False,
        na_values=[""],
        **kw,
    )


def save(name, table, check):
    path = HERE / name
    raw = table.to_csv(index=False, lineterminator="\n", float_format="%.17g").encode()
    if check:
        old = path.read_bytes()
        if path.suffix == ".gz":
            old = gzip.decompress(old)
        if old != raw:
            raise ValueError("Changed result " + name)
    else:
        path.write_bytes(gzip.compress(raw, mtime=0) if path.suffix == ".gz" else raw)


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def registry():
    x = read(HERE / "identities.csv")
    seen = x[x.key.notna()].drop_duplicates("key")
    if not x.CID.is_unique or len(x) != N or not seen.inchikey.is_unique:
        raise ValueError("Incorrect compound table")
    known = seen[seen.role.isin(["listed", "no features"])]
    dev = seen[seen.role.eq("development")]
    if set(known.family) & set(dev.family) or len(dev) != 600 or len(known) != 538:
        raise ValueError("Chemical family crossover or roster drift")
    return x


def rankable():
    x = registry()
    a = (
        x[x.role.isin(["development", "listed"])]
        .drop_duplicates("key")
        .sort_values("key")
        .reset_index(drop=True)
    )
    if a.groupby("group").size().to_dict() != {
        "added": 100,
        "original": 172,
        "outside": 195,
        "training": 600,
    }:
        raise ValueError("Wrong study populations")
    return a[KEY].copy()


def hashes(filemap):
    for f, h in filemap.items():
        if digest(DATA / f) != h:
            raise ValueError(f"Changed source {f}")


def savejson(name, obj, check):
    f = HERE / name
    content = json.dumps(obj, indent=2, sort_keys=True) + "\n"
    if check:
        if f.read_text() != content:
            raise ValueError("Changed registration")
    else:
        f.write_text(content)
