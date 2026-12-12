"""Compare frozen CellGemma responses to human osteoclast array measurements."""

import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path

import numpy as np
import pandas as pd

from predictions import BIS, HERE, NAMES, OBS, predictions, reversal, save

STUDY = "c6073c3af71bcaf095d1109fb45943ba7bf58332709d12ef06bae523952a9da5"
PLATFORM = "d7cd44352127b1e34f3a720ebea86093ef255a38f1612a85a2962b71bde8f394"


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Source file differs")
    return gzip.decompress(path.read_bytes()).decode("utf-8")


def arrays(study, platform):
    txt = read(study, STUDY)
    meta, body = txt.split("!series_matrix_table_begin")

    def names(field):
        line = next(s for s in meta.splitlines() if s.startswith(field + "\t"))
        return next(csv.reader([line], delimiter="\t"))[1:]

    arms = ("Vehicle", "Alendronate", "Risedronate")
    assert names("!Sample_title") == [
        f"{name}, biological rep {i}" for name in arms for i in range(1, 4)
    ]
    assert set(names("!Sample_platform_id")) == {"GPL570"}
    assert all("MAS 5.0" in s for s in names("!Sample_data_processing"))
    data = pd.read_csv(
        io.StringIO(body.strip().split("!series_matrix_table_end")[0]),
        sep="\t",
        index_col=0,
    )
    assert (
        data.columns.tolist() == names("!Sample_geo_accession")
        and len(data.columns) == 9
    )
    assert (
        data.index.is_unique
        and data.ge(0).all().all()
        and np.isfinite(data).all().all()
    )
    anno = (
        read(platform, PLATFORM)
        .split("!platform_table_begin")[1]
        .split("!platform_table_end")[0]
        .strip()
    )
    mapping = pd.read_csv(
        io.StringIO(anno),
        sep="\t",
        quoting=csv.QUOTE_NONE,
        usecols=["ID", "Gene symbol"],
        keep_default_na=False,
    )
    assert mapping.ID.is_unique
    gene = mapping.set_index("ID")["Gene symbol"].str.strip().reindex(data.index)
    ok = (
        gene.notna()
        & ~gene.isin(["", "---"])
        & ~gene.str.contains("///", regex=False, na=True)
    )
    values = np.log2(1 + data[ok]).groupby(gene[ok]).mean()
    print(len(data), "probes", ok.sum(), "unambiguous", len(values), "genes")
    return values


def cosine(a, b):
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return np.nan
    return a @ b / np.linalg.norm(a) / np.linalg.norm(b)


def response(measured, arm, omit=None):
    a = np.arange(3) + 3 * (arm + 1)
    b = np.arange(3)
    return (
        measured.iloc[:, a[a != omit]].mean(axis=1)
        - measured.iloc[:, b[b != omit]].mean(axis=1)
    ).to_numpy()


def run(measured):
    pred = pd.read_csv(HERE / "predicted.csv.gz", index_col="gene")
    assert pred.columns.tolist() == NAMES
    common = pred.index.intersection(measured.index)
    x = measured.loc[common]
    model = pred.loc[common] / np.log(2.0)
    refs = reversal().reindex(common).fillna(0)
    tc = pd.read_csv(HERE / "chemistry.csv", index_col="name")
    assert tc.index.tolist() == NAMES and x.index.equals(model.index)
    print(len(common), "shared genes")
    stats = []
    details = []
    rev = []
    for arm, target in enumerate(OBS):
        other = OBS[1 - arm]
        pred_r = {name: model[name].to_numpy() for name in NAMES}
        opposite = response(x, 1 - arm)
        sim = tc[other].drop(index=other)
        srank = sim.rank(method="min", ascending=False)
        for k in [None, *range(9)]:
            measured_delta = response(x, arm, k)
            other_delta = response(x, 1 - arm, k)
            label = "full" if k is None else x.columns[k]
            scores = pd.Series(
                {m: cosine(v, measured_delta) for m, v in pred_r.items()}
            )
            assert scores.notna().all()
            rank = scores.rank(method="min", ascending=False).astype(int)
            top = scores.sort_values(ascending=False).head(5).index
            assert scores.eq(scores.loc[top[-1]]).sum() == 1
            match = scores[target]
            stats.append(
                {
                    "target": target,
                    "omitted": label,
                    "similarity": match,
                    "rank": rank[target],
                    "opposite_rank": rank[other],
                    "lead_vs_opposite": match - scores[other],
                    "class_in5": len(set(top) & set(BIS)),
                    "first": scores.idxmax(),
                    "arm_cosine": cosine(measured_delta, other_delta),
                }
            )
            if k is not None:
                continue
            panel = model.mean(axis=1).to_numpy()
            baseline = {
                "panel_mean": panel,
                "zero": np.zeros(len(common)),
                "other_measured": opposite,
            }
            for m, v in {**pred_r, **baseline}.items():
                details.append(
                    {
                        "target": target,
                        "name": m,
                        "class_member": m in BIS,
                        "n_genes": len(common),
                        "rank": rank.get(m, np.nan),
                        "cosine": cosine(v, measured_delta),
                        "relative_squared_error": np.sum((v - measured_delta) ** 2)
                        / np.sum(measured_delta**2),
                        "norm_ratio": np.linalg.norm(v)
                        / np.linalg.norm(measured_delta),
                        "tc_to_other": sim.get(m, np.nan),
                        "tc_rank_excluding_anchor": srank.get(m, np.nan),
                    }
                )
            for ref, v in refs.items():
                rev.append(
                    {
                        "target": target,
                        "reference": ref,
                        "genes": np.count_nonzero(v),
                        "observed_cosine": cosine(measured_delta, v.to_numpy()),
                        "predicted_cosine": cosine(pred_r[target], v.to_numpy()),
                    }
                )
    stability = pd.DataFrame(stats)
    table = pd.DataFrame(details)
    alignment = pd.DataFrame(rev)
    full = stability[stability.omitted.eq("full")]
    passed = (
        full["rank"].eq(1).all()
        and full.similarity.gt(0).all()
        and stability.lead_vs_opposite.gt(0).all()
    )
    print("Specificity criterion", passed)
    print(full.to_string(index=False))
    print(alignment.round(4).to_string(index=False))
    return {"comparisons": table, "omissions": stability, "maturation": alignment}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("study", type=Path)
    ap.add_argument("platform", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    save(predictions(), False)
    save(run(arrays(args.study, args.platform)), args.write)
