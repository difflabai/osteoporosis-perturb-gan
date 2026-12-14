"""A treatment experiment and two independent questions about matching signatures."""

import argparse
import gzip
import hashlib
import re
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from response import curve, report

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "current_v17"
sys.path[:0] = [str(PREV), str(HERE.parent)]
from diagnose import weights
from inputs import GROUPS, get_data
from targets import references
from v17 import configuration

GIP = "GSE201100_RNA_Osteoclast_GIPtreatment_DESeq2.txt.gz"
OLD = "GSE246769_RNAcounts_Differentiation.txt.gz"
GENES = [
    "GIPR",
    "GLP2R",
    "GLP1R",
    "DPP4",
    "CALCR",
    "CTSK",
    "ACP5",
    "NFATC1",
    "ATP6V0D2",
    "DCSTAMP",
    "BCL2",
    "BAX",
    "CASP3",
]


def verify(file, digest):
    assert hashlib.sha256(file.read_bytes()).hexdigest() == digest, file
    return file


def norm(x):
    x = np.asarray(x, dtype=float)
    n = np.linalg.norm(x, axis=-1, keepdims=True)
    assert np.isfinite(n).all() and (n > 0).all()
    return x / n


def match(x, y):
    a = x.dropna(axis=1)
    b = y.dropna(axis=1)
    cols = a.columns.intersection(b.columns)
    return norm(a[cols]) @ norm(b[cols]).T, len(cols)


def pairs(source, bone):
    f = verify(
        source / GIP, "fbc457c6a459f5c488ae23b3d56d2b736b54239c7e66712acabfe7cc8955ed08"
    )
    old = verify(
        bone / OLD, "c76dda03a0daa134a05d09be3d9547e1a649da51564cf792b69e27364447eaa9"
    )
    info = []
    for p, digest in [
        (
            source / "GSE201100_series_matrix.txt.gz",
            "8e619548d6822d293999521ec130b923d194b42fc6d0ec9133a13047766e58e2",
        ),
        (
            bone / "GSE246769_series_matrix.txt.gz",
            "d34ee63f844964509d141dbb0a6c658aa647d277d3f67b9cc4aee09f2172fef0",
        ),
    ]:
        with gzip.open(verify(p, digest), "rt") as handle:
            info.append(
                "\n".join(line for line in handle if line.startswith("!Sample_"))
            )
    audit = {}
    for code in ["GSM", "SRX", "SAMN"]:
        a, b = (set(re.findall(code + r"[0-9]+", i)) for i in info)
        assert len(a) == 16 and len(b) == 29
        audit["same_" + code] = len(a & b)
    labels = [f"{g}_D{i}" for g in ("ctrl", "GIP") for i in range(1, 9)]
    assert re.findall(r'"Osteoclast (ctrl|GIP) Donor ([1-8])"', info[0]) == [
        (g, str(i)) for g in ("ctrl", "GIP") for i in range(1, 9)
    ]
    data = pd.read_csv(f, sep="\t")
    counts = data[["raw_" + k for k in labels]]
    assert counts.notna().all().all() and counts.ge(0).all().all()
    valid = data.Symbol.str.fullmatch(r"[A-Za-z0-9_.-]+", na=False)
    table = counts.loc[valid].groupby(data.Symbol).sum()
    profiles, meta = get_data(bone)
    genes = profiles.columns.intersection(table.index)
    controls = np.log1p(table.loc[genes].div(counts.sum()) * 10000).T
    controls.index = labels
    vehicle, treated = controls.iloc[:8].copy(), controls.iloc[8:].copy()
    vehicle.index = treated.index = np.arange(1, 9)
    previous = pd.read_csv(old, sep="\t")
    old_counts = (
        previous.filter(regex="^Donor")
        .set_axis(previous["Annotation.Divergence"].str.split("|", regex=False).str[0])
        .loc[genes]
    )
    audit["same_count_vectors"] = sum(
        (a == b).all()
        for a in old_counts.to_numpy().T
        for b in table.loc[genes].to_numpy().T
    )
    audit["same_symbols"] = len(genes)
    # Donor numbering can be shared. Compare deviations from each series' day mean.
    y = (
        profiles.loc[meta.day == 9, genes]
        .set_axis(meta.loc[meta.day == 9, "donor"])
        .sort_index()
    )
    x = vehicle - vehicle.mean()
    similarity = norm(x) @ norm(y - y.mean()).T
    assert y.index.equals(vehicle.index)
    audit.update(
        same_label_best=int((similarity.argmax(1) == np.arange(len(y))).sum()),
        mean_same=similarity.diagonal().mean(),
        mean_other=similarity[~np.eye(len(y), dtype=bool)].mean(),
    )
    for col in ["GIP", "ctrl"]:
        assert data[[f"rlog_{col}_D{i}" for i in range(1, 9)]].notna().all().all()
    rlog = data.set_index("Symbol")[[f"rlog_{k}" for k in labels]].T.loc[:, genes]
    assert rlog.columns.is_unique
    return (
        vehicle,
        treated,
        pd.DataFrame([audit]),
        profiles,
        meta,
        rlog.to_numpy(),
        table.loc[genes].T.to_numpy(),
    )


def maturation(expr, meta, cut=None):
    train = ~meta.donor.isin(cut if cut is not None else [])
    first = expr.loc[train & meta.day.eq(0)]
    last = expr.loc[train & meta.day.eq(9)]
    assert len(first) > 0 and len(last) > 0
    return last.mean() - first.mean()


def alignment(delta, profiles, meta, dirs):
    old, _ = references()
    archive = {k: -v.dropna() for k, v in old.items()}
    sources = {
        k: []
        for k in (
            *old.keys(),
            "direct",
            "empirical",
            "v17",
            "direct_on_fold_genes",
            "direct_on_archive_genes",
        )
    }
    for i, held in enumerate(GROUPS):
        # Eliminate zero padding from genes selected only by the other folds.
        local = weights(dirs, f"fold{i}")
        keep = local["empirical"].ne(0)
        assert keep.sum() == 256 and keep.equals(local["v17"].ne(0))
        direct = -maturation(profiles, meta, held)
        refs = {
            "direct": direct,
            **{k: -v.loc[keep] for k, v in local.items()},
            **archive,
            "direct_on_fold_genes": direct.reindex(keep.index[keep]),
            "direct_on_archive_genes": direct.reindex(archive["network"].index),
        }
        for k, ref in refs.items():
            coef, n = match(delta.loc[list(held)], ref.to_frame().T)
            sources[k].append((coef[:, 0], n))
    rows = []
    for key, pairs in sources.items():
        r = np.concatenate([x for x, _ in pairs])
        lengths = [n for _, n in pairs]
        signs = np.array(list(product([1, -1], repeat=len(r))))
        rows.append(
            {
                "reference": key,
                "n": len(r),
                "genes_min": min(lengths),
                "genes_max": max(lengths),
                "opposing": (r > 0).sum(),
                "mean_opposition": r.mean(),
                "signed_tail": np.mean(signs @ r >= r.sum() - 1e-12),
                "mean_min_fold": min(v.mean() for v, _ in pairs),
                "mean_max_fold": max(v.mean() for v, _ in pairs),
            }
        )
    return pd.DataFrame(rows)


def markers(c, t, rlog, raw):
    rows = []
    for gene in GENES:
        if gene not in c:
            rows.append({"gene": gene, "present": False})
            continue
        i = c.columns.get_loc(gene)
        diff = t[gene] - c[gene]
        signs = np.array(list(product([1, -1], repeat=len(c))))
        rows.append(
            {
                "gene": gene,
                "present": True,
                "detected_ctrl": (raw[:8, i] > 0).sum(),
                "detected_GIP": (raw[8:, i] > 0).sum(),
                "median_raw_ctrl": np.median(raw[:8, i]),
                "ctrl": c[gene].mean(),
                "treated": t[gene].mean(),
                "difference": diff.mean(),
                "positive": (diff > 0).sum(),
                "absolute_tail": np.mean(abs(signs @ diff) >= abs(diff.sum()) - 1e-12),
                "rlog_diff": (rlog[8:, i] - rlog[:8, i]).mean(),
            }
        )
    return pd.DataFrame(rows)


def retrieve(delta, profiles, meta, dirs):
    panel = pd.read_csv(
        verify(
            HERE.parent / "bisphosphonate/predicted.csv.gz",
            "4e1cf38e679c0588db250450046e2594b1763fe72700b6664378df3907f118d1",
        ),
        index_col="gene",
    ).T
    assert len(panel) == 14 and panel.index[:5].tolist() == [
        k + " acid"
        for k in ("alendronic", "risedronic", "zoledronic", "ibandronic", "pamidronic")
    ]
    refs = {
        "four_hour_GIP": delta,
        "direct": -maturation(profiles, meta).to_frame().T,
        **{key: -v.to_frame().T for key, v in weights(dirs).items()},
    }
    rows = []
    counts = []
    for key, obs in refs.items():
        scores, n = match(obs, panel)
        ranks = pd.DataFrame(
            [scores.mean(0)]
            + [
                np.delete(scores, j, axis=0).mean(0)
                for j in range(len(scores))
                if len(scores) > 1
            ],
            columns=panel.index,
        )
        order = ranks.rank(axis=1, ascending=False, method="first")
        hits = order.iloc[:, :5].le(5).sum(1)
        counts.append(
            {
                "reference": key,
                "n_genes": n,
                "hits": hits.iloc[0],
                "uniform_tail": hypergeom.sf(hits.iloc[0] - 1, 14, 5, 5),
                "omit_min": hits.iloc[1:].min(),
                "omit_max": hits.iloc[1:].max(),
            }
        )
        rows.append(
            pd.DataFrame(
                {
                    "reference": key,
                    "drug": panel.index,
                    "bisphosphonate": np.arange(len(panel)) < 5,
                    "mean_cosine": ranks.iloc[0].to_numpy(),
                    "rank": order.iloc[0].to_numpy(),
                    "best_omission": order.iloc[1:].min().to_numpy(),
                    "worst_omission": order.iloc[1:].max().to_numpy(),
                }
            ).sort_values("rank")
        )
    return pd.concat(rows), pd.DataFrame(counts)


def main(folder, bone, write):
    configuration()
    c, t, audit, x, meta, rlog, raw = pairs(folder, bone)
    dirs = pd.read_csv(
        verify(
            PREV / "directions.csv",
            "572b440dab43116080cf8dc56fef53790e0b9fa2606d4d897d0d476daa4818a1",
        )
    )
    ranks, recovery = retrieve(t - c, x, meta, dirs)
    results = {
        "overlap": audit,
        "held": report(c.to_numpy(), t.to_numpy(), GROUPS),
        "learning": curve(c.to_numpy(), t.to_numpy(), GROUPS),
        "rlog": report(rlog[:8], rlog[8:], GROUPS),
        "maturation": alignment(t - c, x, meta, dirs),
        "markers": markers(c, t, rlog, raw),
        "ranks": ranks,
        "class": recovery,
    }
    for name, df in results.items():
        path = HERE / (name + ".csv")
        csv = df.to_csv(index=False, float_format="%.9g")
        if write:
            path.write_text(csv)
        elif path.read_text() != csv:
            raise ValueError(path)
    print("Verified", len(results), "GIP checks")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("bone", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    main(a.source, a.bone, a.write)
