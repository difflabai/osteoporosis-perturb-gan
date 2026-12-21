"""Six paired non-osteoporosis lesion biopsies. Use them only as a transfer control."""

import argparse
import csv
import gzip
import itertools
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_coverage as c
    from formation_coverage import HERE, P, h, publish, read, stamp
require_local(c, h)
PLAN = "97af91cedd8ac6decb6552a301d6dde435ddaddb"
OUT = P / "paired_lesions"
MATRIX = "GSE250355.matrix.gz"
RAW = "GSE250355_raw_counts_GRCh38.p13_NCBI.tsv.gz"
EXTRA = "GSE250355_CPM_TMM_counts.txt.gz"
SHA = {
    MATRIX: "6e25b3aa87894b56f6dca822d505d79147090b977d70e940f7cef4a5110f2571",
    RAW: "de1d061b3d6589318eab914e8873a7174ec612ede1f96da323b8a7b323a78dc1",
    EXTRA: "1888f20f1bcaed03a8957675d72cbdb8f8453e9740fec00403549d605e9a2592",
}
EXCLUDE = [*h.GENES, *h.tissue.PANEL]
FILES = ["pairs.csv", "scores.csv", "summary.csv", "paired.csv"]
MEASURES = [
    "six",
    "eight",
    "direct",
    "projected",
    "generated",
    "swapped",
    "broad",
    "breakdown",
]


def roster(path):
    with gzip.open(path, "rt") as inp:
        rows = [
            r
            for r in csv.reader(inp, delimiter="\t")
            if r and r[0].startswith("!Sample_")
        ]

    def extract(key, prefix=""):
        (row,) = [
            r[1:] for r in rows if r[0] == "!Sample_" + key and r[1].startswith(prefix)
        ]
        return row

    tab = []
    for gsm, name, drug in zip(
        extract("geo_accession"),
        extract("title"),
        extract("characteristics_ch1", "treatment:"),
        strict=True,
    ):
        stage, code = re.fullmatch(
            r"(Pre|Post)-treatment, RNAseq, patient (DB[0-9]+)", name
        ).groups()
        post = stage == "Post"
        if drug != ("treatment: Denosumab" if post else "treatment: not applicable"):
            raise ValueError("Treatment conflict")
        tab.append({"id": gsm, "participant": code, "post": post})
    q = pd.DataFrame(tab)
    if (
        len(q) != 12
        or not q.id.is_unique
        or q.participant.nunique() != 6
        or q.duplicated(["participant", "post"]).any()
    ):
        raise ValueError("Unpaired biopsies")
    return q.sort_values(["participant", "post"]).reset_index(drop=True)


def matching(raw, extra, assignment, q):
    if (
        len(raw) < 10000
        or not raw.index.equals(extra.index)
        or not assignment.index.equals(raw.index)
        or assignment.isin(EXCLUDE).any()
        or len(set(extra.columns)) != 12
        or not raw.columns.equals(pd.Index(q.id))
    ):
        raise ValueError("Unsafe sample comparison")
    x = np.corrcoef(raw.T, extra.T)[:12, 12:]
    if not np.isfinite(x).all():
        raise ValueError("Nonfinite matching scores")
    best = x.argmax(axis=1)
    cols = extra.columns[best]
    quality = x[np.arange(12), best]
    ok = (
        np.array_equal(x.argmax(axis=0)[best], np.arange(12))
        and np.all(quality > 0.90)
        and (quality > np.sort(x, axis=1)[:, -2]).all()
        and (quality > np.sort(x, axis=0)[-2, best]).all()
        and np.array_equal([a.split("-")[0] for a in cols], q.participant)
    )
    return q.assign(
        tmm=cols,
        match=quality,
        next_match=np.sort(x, axis=1)[:, -2],
        n_genes=len(raw),
        verified=bool(ok),
    )


def datasets(root, source):
    if {k: stamp(root / k) for k in SHA} != SHA:
        raise ValueError("Unexpected lesion study")
    if (
        stamp(source / h.f.bf.bd.HGNC)
        != json.loads(h.pred.MAP.read_bytes())["sources"][h.f.bf.bd.HGNC]
    ):
        raise ValueError("Unverified HGNC")
    names = h.f.bf.bd.dictionaries(source)[0]
    q = roster(root / MATRIX)
    raw = pd.read_csv(root / RAW, sep="\t", dtype={"GeneID": str}).set_index(
        "GeneID", verify_integrity=True
    )
    if set(raw) != set(q.id) or (raw < 0).any().any() or raw.isna().any().any():
        raise ValueError("Unmatched NCBI counts")
    raw = raw.loc[:, q.id].astype(float)
    raw = raw / raw.sum()
    submitted = pd.read_csv(root / EXTRA, sep="\t", dtype=str, keep_default_na=False)
    gids = submitted.entrezgene_id
    select = (
        gids.str.fullmatch(r"[0-9]+")
        & ~gids.duplicated(keep=False)
        & submitted.ensembl_gene_id.str.fullmatch(r"ENSG[0-9]+")
        & ~submitted.ensembl_gene_id.duplicated(keep=False)
    )
    sub = submitted[select].set_index("entrezgene_id", verify_integrity=True)
    cols = sub.columns[sub.columns.str.fullmatch(r"DB[0-9]+-D[0-9]+")]
    tmm = sub.loc[:, cols].astype(float)
    if len(cols) != 12 or tmm.isna().any().any() or (tmm < 0).any().any():
        raise ValueError("Unexpected submitted counts")
    row = raw.index.intersection(tmm.index, sort=False)
    allowed = (
        row.isin(names)
        & ~row.map(names).isin(EXCLUDE)
        & ~sub.loc[row, "external_gene_name"].isin(EXCLUDE).to_numpy()
    )
    without = row[allowed]

    def rename(x):
        x = x.loc[x.index.isin(names)]
        return x.set_axis(x.index.map(names)).T

    data = {
        "original": rename(np.log1p(10000 * raw)),
        "million": rename(np.log1p(1e6 * raw)),
    }
    if len(without) < 10000:
        return q.assign(verified=False, n_genes=len(without)), data
    match = matching(
        np.log1p(1e6 * raw.loc[without]),
        np.log1p(tmm.loc[without]),
        pd.Series(without.map(names), index=without),
        q,
    )
    if match.verified.all():
        data["tmm"] = rename(np.log1p(tmm[match.tmm].set_axis(q.id, axis=1)))
    return match, data


def metrics(x, sign):
    if x.shape != (6,) or not np.isfinite(x).all():
        raise ValueError("Missing change")
    idx = np.random.default_rng(h.f.SEED).integers(0, 6, (5000, 6))
    flips = np.array(list(itertools.product([-1, 1], repeat=6)))
    observed = x.mean()
    null = (flips * x).mean(axis=1)
    p = (np.abs(null) >= abs(observed) - 1e-13).mean()
    lo, hi = np.quantile(x[idx].mean(axis=1), [0.025, 0.975])
    wins = (sign * x > 0) + 0.5 * (x == 0)
    s = {
        "n": len(x),
        "expected": "higher" if sign == 1 else "lower",
        "correct": wins.sum(),
        "ties": int((x == 0).sum()),
        "mean": observed,
        "low": lo,
        "high": hi,
        "p": p,
    }
    return s, wins


def responses(a, m):
    if (
        not set(EXCLUDE) <= set(a)
        or not a.columns.is_unique
        or not np.isfinite(a.to_numpy()).all()
    ):
        raise ValueError("Unresolved markers")
    genes = c.check_shared(m)
    common = m.index.intersection(a.columns, sort=False)
    if len(common) < 10000:
        raise ValueError("Low broad coverage")
    scores = c.focused(a, m, "none")
    scores["broad"] = h.projection(
        a[common].to_numpy(), m.loc[common, "generated"].to_numpy()
    )
    scores["eight"] = a[genes].mean(axis=1).to_numpy()
    scores["breakdown"] = a[h.tissue.PANEL].mean(axis=1).to_numpy()
    for gene in c.SHARED:
        scores["drop_" + gene] = c.focused(a, m, gene)["generated"]
    return scores, len(common)


def evaluate(q, data):
    model = h.models()
    people = q.participant.unique()
    assert len(people) == 6
    changes = []
    stats = []
    paired = []
    for scale, a in data.items():
        lookup = q.pivot(index="participant", columns="post", values="id").loc[people]
        a = a.loc[q.id]
        raw, count = responses(a, model)
        t = pd.DataFrame(raw, index=a.index)
        wins = {}
        for k in t:
            before = t.loc[lookup[False], k].to_numpy()
            after = t.loc[lookup[True], k].to_numpy()
            for code, b, u in zip(people, before, after, strict=True):
                changes.append(
                    {
                        "participant": code,
                        "scale": scale,
                        "method": k,
                        "before": b,
                        "after": u,
                        "change": u - b,
                    }
                )
            s, wins[k] = metrics(after - before, -1 if k == "breakdown" else 1)
            stats.append(dict(scale=scale, method=k, shared=count, **s))
        for key in ("six", "direct", "projected"):
            x = wins["generated"] - wins[key]
            v, _ = metrics(x, 1)
            paired.append(
                {
                    "scale": scale,
                    "control": key,
                    "more": x.sum(),
                    "won": int((x > 0).sum()),
                    "lost": int((x < 0).sum()),
                    "ties": int((x == 0).sum()),
                    "low": v["low"],
                    "high": v["high"],
                }
            )
    return pd.DataFrame(changes), pd.DataFrame(stats), pd.DataFrame(paired)


def decision(t, p):
    methods = set(MEASURES) | {"drop_" + k for k in c.SHARED}
    if (
        set(t.scale) not in ({"original", "million"}, {"original", "million", "tmm"})
        or t.duplicated(["scale", "method"]).any()
        or not all(set(a.method) == methods for _, a in t.groupby("scale"))
        or p.duplicated(["scale", "control"]).any()
        or len(p) != 3 * t.scale.nunique()
    ):
        raise ValueError("Incomplete panel")
    main = t[(t.scale == "original") & (t.method == "generated")].iloc[0]
    short = t[(t.method == "generated") | t.method.str.startswith("drop_")]
    control = t[t.method == "breakdown"]
    form = (
        main.correct == 6
        and main.low > 0
        and short.correct.ge(5).all()
        and (short["mean"] > 0).all()
    )
    resorb = control.correct.ge(5).all() and control["mean"].lt(0).all()
    return {
        "formation": bool(form),
        "breakdown": bool(resorb),
        "advance": bool(form and resorb),
        "model_credit": bool(form and resorb and p.more.ge(2).all()),
    }


def receipt():
    paths = [
        HERE / "formation_pairs.py",
        HERE / "FORMATION_PAIR_PLAN.md",
        c.OUT / "decision.json",
        *[OUT / k for k in FILES],
    ]
    return {str(z.relative_to(HERE)): stamp(z) for z in paths}


def run(root, source, check):
    c.run(None, True)
    if root is not None and source is not None:
        q, data = datasets(root, source)
        out = [q, *evaluate(q, data)]
        for k, z in zip(FILES, out, strict=True):
            publish(OUT / k, z, check)
    elif check and root is None and source is None:
        out = [read(OUT / k) for k in FILES]
    else:
        raise ValueError("Supply both folders, or --check alone to verify the archive")
    result = decision(out[2], out[3])
    publish(
        OUT / "decision.json",
        dict(plan=PLAN, archive=receipt(), inputs=SHA, **result),
        check,
    )
    print(result)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path, nargs="?")
    p.add_argument("source", type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
