"""Recover the target genes from three human osteoclast datasets and the actual prompts."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2] / "scripts")]
import cohorts
from generate import batches, snapshot
from targets import references

# HGNC approved symbols and Ensembl IDs from https://rest.genenames.org/fetch/symbol/{symbol}
# on 12 December 2026. Keep missing genes separate from zero counts.
GENES = {
    "AGTR1": "ENSG00000144891",
    "AGTR2": "ENSG00000180772",
    "AGT": "ENSG00000135744",
    "ACE": "ENSG00000159640",
    "FDPS": "ENSG00000160752",
    "ESR1": "ENSG00000091831",
    "CTSK": "ENSG00000143387",
    "CALCR": "ENSG00000004948",
    "TNFRSF11A": "ENSG00000141655",
}
SHA = {
    "GSE225974_gene_counts_PBMC_OC_080923.txt.gz": "b63b091f555d2722873a4ae6f563930e30493b47283fe6dd1002def33d1e2681",
    "GSE225974_series_matrix.txt.gz": "9a267252b89fea20144536397c6013a3f17956f4549fb661c46fc89e26643778",
    "GSE246769_RNAcounts_Differentiation.txt.gz": "c76dda03a0daa134a05d09be3d9547e1a649da51564cf792b69e27364447eaa9",
    "GSE246769_series_matrix.txt.gz": "d34ee63f844964509d141dbb0a6c658aa647d277d3f67b9cc4aee09f2172fef0",
}
THIRD = "GSE341844_normalised_EM_table.csv.gz"
THIRD_SHA = "e5186e00971887f2843782059a5c712d8412096f610a7fc56dd5f30317c2db27"


def summarize(data, accession, label, units, genes=GENES):
    rows = []
    for gene in genes:
        v = data.reindex(columns=genes)[gene]
        assert v.isna().all() or (v.notna().all() and v.ge(0).all())
        rows.append(
            {
                "study": accession,
                "group": label,
                "gene": gene,
                "unit": units,
                "n_samples": len(v),
                "n_available": v.count(),
                "detected": int(v.gt(0).sum()) if v.notna().any() else None,
                "mean": v.mean(),
                "median": v.dropna().median(),
                "maximum": v.max(),
            }
        )
    return rows


def tables(data, external, genes=GENES):
    cohorts.DATA = data
    for name, expectation in SHA.items():
        if cohorts.file_hash(data / name) != expectation:
            raise ValueError("Wrong input file " + name)
    if cohorts.file_hash(external / THIRD) != THIRD_SHA:
        raise ValueError("Wrong independent study file")
    first, labels = cohorts.osteoclast()
    second, groups = cohorts.external_osteoclast()
    third = pd.read_csv(external / THIRD, sep="\t", index_col="ID").T
    assert third.columns.is_unique and len(third) == 8
    third = third.rename(columns={v: g for g, v in genes.items()})
    first = np.expm1(first) * 100
    second = np.expm1(second) * 100
    rows = []
    by_day = {}
    for day in (0, 2, 5, 9):
        sel = labels.loc[labels.day == day, "donor"]
        assert sel.is_unique
        vals = first.loc[sel.index].set_axis(sel)
        by_day[day] = vals
        rows += summarize(vals, "GSE246769", f"day{day}", "CPM", genes)
    for cell in ("PBMC", "OC-like cells"):
        vals = second.loc[groups["cell type"] == cell]
        assert len(vals) == 8
        rows += summarize(vals, "GSE225974", cell, "CPM", genes)
    for prefix in ("dc_OC", "mo_OC"):
        vals = third.loc[[f"{prefix}_r{i}" for i in range(1, 5)]]
        rows += summarize(vals, "GSE341844", prefix, "supplied normalized", genes)
    pairs = []
    delta = by_day[9].subtract(by_day[0]).reindex(columns=genes)
    for name in genes:
        v = delta[name].dropna()
        pairs.append(
            {
                "gene": name,
                "paired_n": len(v),
                "mean_change_cpm": v.mean(),
                "median_change_cpm": v.median(),
                "increase": (v > 0).sum(),
                "decrease": (v < 0).sum(),
                "tie": (v == 0).sum(),
            }
        )
    refs, _ = references()
    table = pd.DataFrame(index=genes.keys())
    for key, series in refs.items():
        table[key + "_weight"] = series.reindex(table.index)
    for _, cfg, prompts, baseline in batches(HERE.parent, snapshot()):
        source, after = (
            prompts[0].split("\nSource: ")[1].split("\n\nMean Global prediction: ")
        )
        mean = after.split("\nTarget:")[0]
        table["decoder_basis"] = table.index.isin(baseline.index)
        for name, contents in [("source", source), ("mean", mean)]:
            words = contents.split()
            assert len(words) == 1000
            table[cfg["profile"] + "_" + name + "_rank"] = [
                words.index(g) + 1 if g in words else np.nan for g in table.index
            ]
    return {
        "expression": pd.DataFrame(rows),
        "paired_expression": pd.DataFrame(pairs),
        "coverage": table.rename_axis("gene").reset_index(),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "data",
        type=Path,
        help="Directory of the original four expression and metadata files",
    )
    ap.add_argument("external", type=Path, help="Directory containing " + THIRD)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for label, df in tables(args.data, args.external).items():
        f = HERE / (label + ".csv")
        if args.write:
            df.to_csv(f, index=False, float_format="%.9g")
        else:
            pd.testing.assert_frame_equal(
                df, pd.read_csv(f), check_dtype=False, rtol=1e-6, atol=1e-7
            )
        print(label, len(df), "rows")
