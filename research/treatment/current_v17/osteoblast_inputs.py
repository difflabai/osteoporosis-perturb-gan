"""Collect pre-existing measurements for resolved drugs without opening the target assay."""

import argparse
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

import h5py
import numpy as np
import pandas as pd

import osteoblast_data as data
from osteoblast_data import ROOT, s

sys.path.insert(0, str(s.LUNG / "lincs"))
import catalogue
import extract
from signature import mean_lines, nearest, unit

LAB = ROOT / "lab"


def out(name, t, check):
    s.save(LAB / name, t, check)


def collect(v, check):
    links = catalogue.library()
    links = links[links.key.isin(v.key)]
    out("links.csv", links, check)
    a = catalogue.info()
    a = a[a.pert_time.eq(24) & a.qc_pass.eq(1) & a.pert_dose.between(0.1, 20)]
    t = a.merge(links[["key", "pert_id"]], on="pert_id", validate="m:1")
    rec = catalogue.read("geneinfo_beta.txt")
    file = Path(os.environ["LINCS"]) / "cp_coeff_mat.gctx"
    print("Verifying LINCS", len(t), len(links), flush=True)
    extract.verify(file)
    with h5py.File(file, "r") as h:
        ids = h["0/META/COL/id"][:].astype(str).ravel()
        genes = h["0/META/ROW/id"][:].astype(str).ravel()
        lm = np.isin(genes, rec.loc[rec.feature_space.eq("landmark"), "gene_symbol"])
        if (
            len(set(ids)) != len(ids)
            or len(ids) != 718157
            or len(set(genes)) != 12327
            or len(genes) != 12327
            or lm.sum() != 978
        ):
            raise ValueError("Wrong LINCS axes")
        if list(genes[lm]) != list(
            pd.read_csv(s.WIDE / "vectors.csv.gz", nrows=0).columns[2:]
        ):
            raise ValueError("Mismatched landmark order")
        t["row"] = pd.Index(ids).get_indexer(t.sig_id)
        t = t.sort_values(["row", "sig_id"]).reset_index(drop=True)
        rows = t.loc[t.row.ge(0), "row"].to_numpy()
        if not t.sig_id.is_unique or not len(rows):
            raise ValueError("Missing signatures")
        print("Selecting", len(rows), flush=True)
        x = extract.select(h["0/DATA/0/matrix"], rows)
    t["index"] = pd.Index(rows).get_indexer(t.row)
    if not np.array_equal(t["index"].ge(0), t.row.ge(0)):
        raise ValueError("Mismatched signatures")
    parts = []
    for start in range(0, len(rows), 2000):
        u = x[start : start + 2000]
        parts.append(np.isfinite(u).all(1) & (np.linalg.norm(u[:, lm], axis=1) > 0))
    t["usable"] = t.row.isin(rows[np.concatenate(parts)])
    z = nearest(t[t.usable], 2.5)
    z = z[z.distance.le(1)]
    t["near"] = t.sig_id.isin(z.sig_id)
    cols = [
        "key",
        "sig_id",
        "pert_id",
        "cell_iname",
        "pert_dose",
        "row",
        "qc_pass",
        "pert_time",
        "usable",
        "near",
    ]
    out("sources.csv.gz", t[cols], check)
    vec = []
    for key, g in z.groupby("key"):
        code, _ = pd.factorize(g.cell_iname, sort=True)
        direction = unit(mean_lines(unit(x[g["index"].to_numpy()][:, lm]), code))
        if not np.isclose(np.linalg.norm(direction), 1):
            raise ValueError("Missing profile")
        vec.append(dict(key=key, **dict(zip(genes[lm], direction, strict=True))))
    out("vectors.csv.gz", pd.DataFrame(vec), check)
    print("Near", len(vec), flush=True)


def image_data(v, folder, check):
    with patch.object(s, "IN", LAB):
        q = s.images(v, folder, check)
        out("image_matches.csv", q, check)
        w = s.counts(v, check)
        out("count_matches.csv", w, check)
    print(
        "Images and counts",
        q.length.notna().sum(),
        w[["low", "high"]].notna().all(axis=1).sum(),
        flush=True,
    )


def merge(v):
    links = s.table(LAB / "links.csv")
    t = s.table(LAB / "sources.csv.gz")
    z = t[t.near]
    a = v.rename(columns={"plates": "source_plates"}).copy()
    a["linked"] = a.key.isin(links.key)
    a["qc"] = a.key.isin(t.key)
    a["rna"] = a.key.isin(z.key)
    a["lines"] = a.key.map(z.groupby("key").cell_iname.nunique()).fillna(0).astype(int)
    a["exact"] = a.key.isin(z[z.pert_dose.eq(2.5)].key)
    if set(s.table(LAB / "vectors.csv.gz").key) != set(a.key[a.rna]):
        raise ValueError("Unmatched RNA")
    prior = s.read(s.ROOT / "extended/enrolled.csv").set_index(
        "inchikey", verify_integrity=True
    )
    a["listing"] = a.key.map(prior.group).fillna("outside")
    a["listed"] = a.listing.isin(["original", "added"])
    q = s.table(LAB / "image_matches.csv")
    w = s.table(LAB / "count_matches.csv")
    a = a.merge(q, on="key", validate="1:1").merge(
        w, on="key", how="left", validate="1:1"
    )
    a["image"] = a.length.notna()
    a["count"] = a[["low", "high"]].notna().all(axis=1)
    if (
        list(a.key) != list(v.key)
        or (a.exact & ~a.rna).any()
        or (a.rna & ~a.qc).any()
        or (a.qc & ~a.linked).any()
    ):
        raise ValueError("Lost rows")
    return a


def receipt():
    files = [
        s.HERE / "osteoblast_inputs.py",
        s.OUT / "inputs.json",
        s.ROOT / "extended/enrolled.csv",
        ROOT / "inputs.json",
        *(s.LUNG / "lincs" / q for q in ("catalogue.py", "extract.py", "signature.py")),
        *sorted(LAB.glob("*.csv*")),
    ]
    return {
        "pins": catalogue.PINS,
        "matrix": extract.ETAG,
        "files": {
            str(p.relative_to(s.ROOT) if p.is_relative_to(s.ROOT) else p.name): s.stamp(
                p
            )
            for p in files
        },
    }


def frozen():
    s.frozen()
    if json.loads((LAB / "inputs.json").read_text()) != receipt():
        raise ValueError("Changed measurements")
    t = s.table(LAB / "coverage.csv")
    pd.testing.assert_frame_equal(t, merge(data.frozen()), check_exact=True)
    return t


def run(task, folder, check):
    if not __debug__:
        raise ValueError("Validation requires assertions")
    s.frozen()
    v = data.frozen()
    if task in ("rna", "all"):
        collect(v, check)
    if task in ("images", "all"):
        image_data(v, folder, check)
    if task in ("join", "all"):
        out("coverage.csv", merge(v), check)
        out("inputs.json", receipt(), check)
        t = frozen()
        print(
            t[["linked", "qc", "rna", "exact", "count", "image", "listed"]]
            .sum()
            .to_dict(),
            flush=True,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("task", choices=["rna", "images", "join", "all"])
    p.add_argument("--jump", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.task in ("images", "all") and not a.jump:
        p.error("--jump path required")
    run(a.task, a.jump, a.check)
