"""Load the original count tables and match expression columns to GEO metadata."""
import csv
import gzip
import hashlib
import io
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
SEEDS = (11, 29, 47)


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def series(accession):
    path = DATA / f"{accession}_series_matrix.txt.gz"
    with gzip.open(path, "rt") as f:
        text = f.read()
    pre, table = text.split("!series_matrix_table_begin", 1)
    fields = {}
    for row in csv.reader(io.StringIO(pre), delimiter="\t"):
        if row and row[0].startswith("!Sample_"):
            fields.setdefault(row[0][8:], []).append(row[1:])
    metadata = pd.DataFrame(index=fields["geo_accession"][0])
    metadata["title"] = fields["title"][0]
    if not metadata.index.is_unique:
        raise ValueError("Repeated sample accession")
    for row in fields.get("characteristics_ch1", []):
        if all(": " in item for item in row):
            keys, values = zip(*(item.split(": ", 1) for item in row))
            if len(set(keys)) == 1:
                metadata[keys[0]] = values
    return metadata, table.split("!series_matrix_table_end")[0].strip()


def osteoclast():
    raw = pd.read_csv(DATA / "GSE246769_RNAcounts_Differentiation.txt.gz", sep="\t")
    annotation = raw["Annotation.Divergence"].str.split("|", regex=False)
    counts = raw.filter(regex=r"^Donor[0-9]+_d[0-9]+$").set_axis(annotation.str[0])
    metadata, _ = series("GSE246769")
    parts = metadata.title.str.extract(r"^Osteoclast day (\d+) in vitro Donor (\d+)$")
    metadata["day"] = parts[0].astype(int)
    metadata["donor"] = parts[1].astype(int)
    columns = [f"Donor{d}_d{t}" for d, t in zip(metadata.donor, metadata.day)]
    if len(set(columns)) != len(columns) or set(columns) != set(counts.columns) or not counts.index.is_unique:
        raise ValueError("Count table disagrees with the GEO sample manifest")
    counts = counts.loc[:, columns].set_axis(metadata.index, axis=1)
    # Normalize against the full library before restricting the gene panel.
    log = np.log1p(counts.div(counts.sum(), axis=1) * 10000)
    return log.loc[annotation.str[-1].eq("protein-coding").to_numpy()].T, metadata


def paired_signature(expr, metadata):
    early = expr.loc[metadata.day.eq(0)].set_axis(metadata.loc[metadata.day.eq(0), "donor"])
    late = expr.loc[metadata.day.eq(9)].set_axis(metadata.loc[metadata.day.eq(9), "donor"])
    donors = early.index.intersection(late.index)
    return (late.loc[donors] - early.loc[donors]).mean(), donors.tolist()


def external_osteoclast():
    counts = pd.read_csv(DATA / "GSE225974_gene_counts_PBMC_OC_080923.txt.gz", sep="\t", index_col=0)
    metadata, _ = series("GSE225974")
    columns = [re.search(r"(\d+)$", title).group(1) for title in metadata.title]
    if len(set(columns)) != len(columns) or set(columns) != set(counts.columns):
        raise ValueError("Ambiguous external sample mapping")
    counts = counts.loc[:, columns].set_axis(metadata.index, axis=1).groupby(level=0).sum()
    log = np.log1p(counts.div(counts.sum(), axis=1) * 10000)
    return log.T, metadata


def bmd_cohort(accession):
    metadata, table = series(accession)
    probes = pd.read_csv(io.StringIO(table), sep="\t", index_col=0)
    if not probes.columns.equals(metadata.index) or not probes.index.is_unique:
        raise ValueError("Unexpected microarray sample or probe IDs")
    if accession == "GSE56815":
        status = metadata["bone mineral density"].map({"high BMD": 0, "low BMD": 1})
    else:
        status = metadata.title.str.extract(r"Monocyte (High|Low) PBM \d+$")[0].map({"High": 0, "Low": 1})
    metadata["low"] = status.astype(int)
    return probes, metadata
