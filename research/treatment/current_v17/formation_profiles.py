"""Reconstruct the 40 fitted models and freeze out-of-study predictions without external RNA."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_fit as f
    from formation_fit import HERE, SEEDS, STEPS, P, publish, stamp
with local_imports():
    import reconstruct
    from context_data import read
require_local(f, reconstruct, f.bf.bd)
METHODS = ("direct", "projected", "generated")
TARGETS = ["PTH1R", "FDPS", "SOST", "TNFSF11", "CTSK", "CALCR"]
LAST = STEPS[-1]
OLD = HERE / "context/differences.csv.gz"
PANEL = HERE / "everyday/targets.csv"
LINKS = HERE / "everyday/links.csv"
MAP = HERE / "blood/data.json"
FILES = [
    "profiles.npz",
    "rankings.csv",
    "choices.csv",
    "panel.csv",
    "targets.csv",
    "profile_map.csv.gz",
]


def histories(job, x, g):
    space, x, mask = f.space(x, g, job)
    coord = space.coord[mask].astype(float)
    beta = reconstruct.coefficient(coord, x[mask])

    def contrast(a):
        y = space.labels[mask]
        return a[y == 1].mean(axis=0) - a[y == 0].mean(axis=0)

    out = {"direct": contrast(x[mask]), "projected": contrast(coord) @ beta}
    for seed in SEEDS:
        with np.load(f.path(space.name, seed), allow_pickle=False) as z:
            if f.bf.verify(z, space.name, seed, space.signature()) != "completed":
                raise ValueError("Fit failed")
            for step in STEPS:
                supp = z[f"support_{step}"].astype(float).mean(axis=1)
                out[f"generated_{step}_{seed}"] = (supp[1] - supp[0]) @ beta
    for step in STEPS:
        out[f"generated_{step}"] = np.mean(
            [out[f"generated_{step}_{seed}"] for seed in SEEDS], axis=0
        )
    return out


def average(h, size=16):
    return {
        k: np.mean(
            [
                h[f"f{i}-{size}"][k if k != "generated" else f"generated_{LAST}"]
                for i in range(5)
            ],
            axis=0,
        )
        for k in METHODS
    }


def mapping(source, g):
    ref = json.loads(MAP.read_bytes())["sources"]
    if stamp(source / f.bf.bd.HGNC) != ref[f.bf.bd.HGNC]:
        raise ValueError("Different gene names")
    _, names, _ = f.bf.bd.dictionaries(source)
    ids = pd.DataFrame({"target": g, "gene": [names.get(a, "") for a in g]})
    links = read(LINKS)
    if not all(names[row.target] == row.gene for row in links.itertuples()):
        raise ValueError("Gene conflict")
    older = read(OLD).set_index("gene", verify_integrity=True)
    ids["shared"] = ids.gene.isin(older.index) & ids.gene.ne("")
    known = ids.loc[ids.shared]
    if known.gene.duplicated().any() or len(known) < 5000:
        raise ValueError("Insufficient overlap")
    return ids, older


def by_gene(ids, older, av):
    genes = ids.loc[ids.shared, "gene"].tolist()
    early = pd.DataFrame(av, index=ids.gene).iloc[np.flatnonzero(ids.shared)]
    now = early.abs().rank(method="average", pct=True)
    then = older.loc[genes, list(METHODS)].abs().rank(method="average", pct=True)
    panel = read(LINKS).set_index("gene")
    rows = []
    for method in METHODS:
        for name in TARGETS:
            key = panel.loc[[name], "target"].unique().item()
            new = (
                float(av[method][ids.index[ids.target.eq(key)].item()])
                if key in ids.target.values
                else None
            )
            old = float(older.loc[name, method]) if name in older.index else None
            a, b = (
                (float(now.loc[name, method]), float(then.loc[name, method]))
                if name in now.index
                else (None, None)
            )
            rows.append(
                {
                    "method": method,
                    "target": key,
                    "gene": name,
                    "formation": new,
                    "breakdown": old,
                    "formation_pct": a,
                    "breakdown_pct": b,
                    "combined": (a + b) / 2 if a is not None else None,
                    "n": len(genes),
                }
            )
    return pd.DataFrame(rows)


def panel():
    q = read(PANEL)[["parent", "drug", "target", "gene"]]
    if not q.parent.is_unique or set(q.gene) - {""} != set(TARGETS):
        raise ValueError("Changed original panel")
    if not read(LINKS).groupby("parent").target.nunique().eq(1).all():
        raise ValueError("Multi-target rule required")
    return q


def rank(scores, q):
    rows = []
    contrasts = []
    for method in METHODS:
        tab = scores.loc[scores.method.eq(method)].set_index(
            "gene", verify_integrity=True
        )
        for tissue in ("formation", "breakdown", "combined"):
            side = tab[tissue].abs()
            values = q.gene.map(side)
            places = values.rank(method="min", ascending=False)
            rows.append(
                q.assign(method=method, tissue=tissue, score=values, rank=places)
            )
            for trial, drug in [
                ("NCT00051558", "alendronate"),
                ("NCT01709110", "risedronate"),
            ]:
                a, b = side.loc["PTH1R"], side.loc["FDPS"]
                pick = (
                    "missing"
                    if not np.isfinite([a, b]).all()
                    else "tie"
                    if a == b
                    else "teriparatide"
                    if a > b
                    else drug
                )
                contrasts.append(
                    {
                        "trial": trial,
                        "tissue": tissue,
                        "method": method,
                        "first": "teriparatide",
                        "second": drug,
                        "first_score": a,
                        "second_score": b,
                        "choice": pick,
                    }
                )
    return pd.concat(rows, ignore_index=True), pd.DataFrame(contrasts)


def pack(h, g, check):
    out = P / "profiles.npz"
    flat = {
        "genes": g,
        **{name + "_" + what: v for name, a in h.items() for what, v in a.items()},
    }
    if not check:
        np.savez_compressed(out, **flat)
    with np.load(out, allow_pickle=False) as z:
        if set(flat) != set(z.files):
            raise ValueError("Different prediction set")
        for key, x in flat.items():
            np.testing.assert_array_equal(x, z[key])


def receipt():
    if f.receipt() != json.loads((P / "manifest.json").read_bytes()):
        raise ValueError("Training script or inputs changed")
    files = [
        MAP,
        OLD,
        PANEL,
        LINKS,
        *[
            HERE / k
            for k in [
                "formation_profiles.py",
                "reconstruct.py",
                "context_data.py",
                "blood_data.py",
                "iteration_scope.py",
            ]
        ],
        P / "manifest.json",
        *[P / k for k in FILES],
    ]
    files.extend(f.path(job[0], s) for job in f.jobs() for s in SEEDS)
    return {str(x.relative_to(HERE)): stamp(x) for x in files}


def frozen():
    if receipt() != json.loads((P / "lock.json").read_bytes()):
        raise ValueError("Changed formation prediction")
    with np.load(P / "profiles.npz", allow_pickle=False) as z:
        h = {
            j[0]: {
                k[len(j[0]) + 1 :]: z[k] for k in z.files if k.startswith(j[0] + "_")
            }
            for j in f.jobs()
        }
        return h, z["genes"]


def run(root, source, check):
    f.bf.eligible()
    x, _, g = f.data(root)
    h = {j[0]: histories(j, x, g) for j in f.jobs()}
    pack(h, g, check)
    ids, older = mapping(source, g)
    scores = by_gene(ids, older, average(h))
    q = panel()
    ranklist, pairs = rank(scores, q)
    for name, val in zip(FILES[1:], (ranklist, pairs, q, scores, ids), strict=True):
        publish(P / name, val, check)
    publish(P / "lock.json", receipt(), check)
    frozen()
    print(len(g), int(ids.shared.sum()), len(pairs))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path, nargs="?")
    p.add_argument("source", type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.root and a.source:
        run(a.root, a.source, a.check)
    elif a.check and not a.root:
        frozen()
    else:
        p.error(
            "Give both the training directory and the gene names directory, or --check"
        )
