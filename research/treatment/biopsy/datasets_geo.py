"""Verify GEO samples and libraries independently of sample column order."""

import argparse
import csv
import gzip
import hashlib
import re
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CENT = "GSE141610"
ENRICH = "GSE141595"
EST = "GSE72815"
STUDIES = (CENT, ENRICH, EST)
EPISODES = {CENT: "centrifuged", ENRICH: "enriched", EST: "estradiol"}
WORKBOOK = "41467_2019_14003_MOESM6_ESM.xlsx"


def verify(folder, download=False):
    t = pd.read_csv(HERE / "sources.csv")
    if len(t) != 7 or not t.file.is_unique:
        raise ValueError("Wrong file list")
    for row in t.itertuples():
        dest = folder / row.file
        if download and not dest.exists():
            folder.mkdir(exist_ok=True, parents=True)
            with urllib.request.urlopen(row.url, timeout=120) as f:
                blob = f.read()
            if hashlib.sha256(blob).hexdigest() != row.sha256:
                raise ValueError("Unexpected download")
            dest.write_bytes(blob)
        if hashlib.sha256(dest.read_bytes()).hexdigest() != row.sha256:
            raise ValueError("Source changed " + row.file)


def labels(folder, k):
    with gzip.open(folder / (k + "_series_matrix.txt.gz"), "rt") as f:
        fields = [
            row
            for row in csv.reader(f, delimiter="\t")
            if row and row[0].startswith("!Sample_")
        ]

    def field(name, prefix=""):
        hits = [
            r[1:]
            for r in fields
            if r[0] == "!Sample_" + name and r[1].startswith(prefix)
        ]
        if len(hits) != 1:
            raise ValueError("Missing metadata")
        return hits[0]

    title = field("title")
    if k == EST:
        tr = field("source_name_ch1")
        arm = {"Old Woman": 0, "Old Woman + Estrogen": 1, "Young Woman": 2}
        names = [v.lower() for v in title]
        code = [arm[t] for t in tr]
        expected = [19, 20, 19]
    elif k in (CENT, ENRICH):
        tr = field("characteristics_ch1", "treatment: ")
        age = field("characteristics_ch1", "age: ")
        names = []
        code = []
        for a, t, b in zip(age, title, tr, strict=True):
            if a != "age: 60-79 years":
                if k != ENRICH or a != "age: 25-37 years":
                    raise ValueError("Unexpected sample")
                continue
            arm = b.removeprefix("treatment: ")
            if k == CENT:
                label, sample = re.fullmatch(
                    r"(Denosumab|Placebo) \[(CB_\d+)\]", t
                ).groups()
                if arm != label:
                    raise ValueError("Title contradicts treatment")
            else:
                sample = re.fullmatch(r"SB\d+", t).group(0)
            names.append("s_" + sample + "_GeneCount")
            code.append({"Placebo": 0, "Denosumab": 1}[arm])
        expected = [15, 15]
    else:
        raise ValueError("Unknown series")
    if len(set(names)) != len(names) or np.bincount(code).tolist() != expected:
        raise ValueError("Wrong participants")
    return pd.Series(code, index=names)


def align(frame, groups, symbol):
    names = frame.columns[6:]
    if (
        not groups.index.is_unique
        or not names.is_unique
        or set(names) != set(groups.index)
    ):
        raise ValueError("Mismatched samples")
    raw = frame.loc[:, groups.index].to_numpy(dtype=float).T
    if (
        not np.isfinite(raw).all()
        or raw.min() < 0
        or not np.equal(raw, np.rint(raw)).all()
    ):
        raise ValueError("Raw integers required")
    total = raw.sum(axis=1)
    if total.min() <= 0 or frame[symbol].eq("").any():
        raise ValueError("Empty library or missing symbols")
    values = pd.DataFrame(np.log1p(raw * 10000 / total[:, None]), columns=frame[symbol])
    return values.T.groupby(level=0).mean().T, groups.to_numpy(dtype=int)


def series(folder, k):
    if not (HERE / "vectors.csv.gz").exists():
        raise ValueError("First freeze maturation predictions")
    if k == EST and not (HERE / "transfer.csv.gz").exists():
        raise ValueError("First freeze estradiol RNA forecasts")
    groups = labels(folder, k)
    (path,) = folder.glob(k + "*.csv.gz")
    frame = pd.read_csv(path, keep_default_na=False, low_memory=False)
    return align(frame, groups, "GeneID" if k == EST else "GeneName")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--download", action="store_true")
    a = ap.parse_args()
    verify(a.folder, a.download)
    for k in STUDIES:
        print(k, labels(a.folder, k).value_counts().to_dict())
