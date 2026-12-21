"""Hold out test drugs and their families while changing the two bone-cell inputs."""

import argparse
import json

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_bridge as b
    from formation_bridge import HERE, ROOT, WIDE, F, publish, r, read, stamp
require_local(b, r)
ROUND = ROOT.parent / "rounds/2026-12-21-bone-formation"
NAMES = {"formation": "Formation", "breakdown": "Breakdown"}
GEM = {
    (t, k): f"{n} · CellGemma · {r.TAGS[k]}" for t, n in NAMES.items() for k in r.PAIRS
}
COMBINED = {key: "Tissue + " + name for key, name in GEM.items()}
RNA = {key: name.replace("CellGemma", "reversal") for key, name in GEM.items()}
BOTH = {key: "Reversal + " + name for key, name in GEM.items()}
MAIN = COMBINED["formation", "generated"]
COMPS = [
    *r.inputs.COMPS,
    r.inputs.PRIME,
    r.MAIN,
    "Training mean",
    COMBINED["breakdown", "generated"],
    COMBINED["formation", "direct"],
    COMBINED["formation", "projected"],
]
PAIR = ["COL1A1", "SPP1"]
LOCK = F / "lock.json"
INDEX = F / "rankings.csv.gz"


def vectors(t, bits, v):
    pre = r.unpack(bits[:, 0])
    np.testing.assert_array_equal(pre, np.tile(pre[: len(v) + 1], (8, 1)))
    rep = {}
    for tissue in NAMES:
        mask = t.tissue.eq(tissue).to_numpy()
        block = t.loc[mask].reset_index(drop=True)
        for method, x in r.drug_vectors(block, bits[mask], v).items():
            rep[tissue, method] = x
    if set(rep) != set(GEM):
        raise ValueError("Missing network output")
    return rep


def check_features(rep, v):
    t = v[["key", "family", "test"]].copy()
    for pair, a in rep.items():
        name = ".".join(pair)
        t[name + ".length"] = np.linalg.norm(a, axis=1)
        for other, z in rep.items():
            if other > pair:
                t[name + ".vs." + ".".join(other)] = r.similarity(a, z)
    return t


def landmarks():
    axes = {}
    for tissue, path in [("formation", F), ("breakdown", r.OUT)]:
        a = read(path / "differences.csv.gz").set_index("gene", verify_integrity=True)
        for k in r.PAIRS:
            axes[RNA[tissue, k]] = a[k]
    axes = pd.DataFrame(axes).dropna()
    z = read(WIDE / "vectors.csv.gz")
    q = (
        z.loc[z.pool.eq(r.NEAR)]
        .drop(columns="pool")
        .set_index("key", verify_integrity=True)
    )
    genes = q.columns.intersection(axes.index)
    shared = set(q) & set(b.p.read(b.p.P / "profile_map.csv.gz").gene)
    markers = {"COL1A1", "SPARC", "SPP1", "BGLAP", "ALPL", "GJA1", "IBSP", "SP7"}
    if (
        len(genes) < 600
        or not genes.is_unique
        or set(PAIR) != set(q) & markers
        or not set(PAIR) <= shared
    ):
        raise ValueError("Unexpected landmark coverage")
    result = pd.DataFrame(
        r.unit(q[genes].to_numpy()) @ r.unit(-axes.loc[genes].to_numpy().T).T,
        index=q.index,
        columns=axes.columns,
    )
    pair = q[PAIR]
    for marker in PAIR:
        result["Lower " + marker] = -pair[marker]
    result["Two markers · lower"] = -pair.mean(axis=1)
    w = axes.loc[PAIR, RNA["formation", "generated"]].to_numpy()
    result["Two markers · ParticleGAN"] = -(pair.to_numpy() @ w) / np.linalg.norm(w)
    return result, len(genes)


def fit(v, chem, y, order, rep, strict):
    ok = np.ones(len(v), bool)
    if strict:
        identity = read(WIDE / "identity.csv")
        if not identity.key.equals(v.key) or identity.strict.dtype != bool:
            raise ValueError("Unmatched identities")
        ok = identity.strict.to_numpy()
    train = r.fit.eligible(v) & ok
    test = np.flatnonzero(ok & v.test.to_numpy())
    if (
        not np.isnan(y[test]).all()
        or train[test].any()
        or not np.isfinite(y[train]).all()
    ):
        raise ValueError("Test data reached training")
    matrices = {
        GEM[key]: (chem + r.roster.kernels.cosine(x)) / 2 for key, x in rep.items()
    }
    scores, audit = r.fit.predict(v, y, chem, matrices, train, test, order, False)
    if set(scores) != set(r.fit.FRACS):
        raise ValueError("Missing training size")
    return scores, pd.DataFrame(audit).assign(strict=strict)


def add_scores(z, tissue, rev):
    out = z.copy()
    tissue = tissue.loc[z.index]
    for key, method in GEM.items():
        rank = z[method].rank(pct=True)
        out[COMBINED[key]] = (0.5 * (rank + tissue.rank(pct=True))).round(13)
        out[BOTH[key]] = (
            0.5 * (rank + rev.loc[z.index, RNA[key]].rank(pct=True))
        ).round(13)
    return out.join(rev, validate="1:1")


def predictions(v, chem, y, order, rep):
    old = r.frozen()
    z = read(WIDE / "signals.csv")
    tissue = z[z.pool.eq(r.NEAR)].set_index("key", verify_integrity=True)[r.inputs.MAIN]
    rev, n = landmarks()
    if set(tissue.index) != set(rev.index):
        raise ValueError("Unmatched RNA")
    tables = []
    checks = []
    for strict in [False, True]:
        pred, audit = fit(v, chem, y, order, rep, strict)
        checks.append(audit.assign(landmarks=n))
        for frac, x in pred.items():
            a = add_scores(x[x.index.isin(tissue.index)], tissue, rev)
            pools = ("strict", "strict near") if strict else (r.OPEN, r.NEAR)
            for pool, item in zip(pools, (x, a), strict=True):
                current = r.fit.ranked(v, item, pool, frac)
                previous = old[(old.pool == pool) & (old.fraction == frac)]
                if (
                    previous.empty
                    or set(previous.rule) & set(current.rule)
                    or any(
                        set(q.key) != set(item.index)
                        for _, q in previous.groupby("rule")
                    )
                ):
                    raise ValueError("Mismatched methods or interventions")
                tables.extend([previous, current])
    return pd.concat(tables, ignore_index=True), pd.concat(checks, ignore_index=True)


def metadata():
    files = [
        INDEX,
        ROUND / "round.json",
        ROUND / "picks.json",
        F / "features.csv.gz",
        F / "training.csv",
        b.INFER,
        HERE / "formation_bridge_rank.py",
        r.OUT / "lock.json",
        WIDE / "fit.py",
        WIDE / "inputs.py",
        ROOT / "morphology/training.csv",
        ROOT / "morphology/parents.csv",
    ]
    return {
        "plan": b.PLAN,
        "model": MAIN,
        "controls": COMPS,
        "kernel": stamp(r.cf.CODE / "morphology/kernels.py"),
        "files": {str(f.relative_to(ROOT.parent)): stamp(f) for f in files},
    }


def frozen():
    r.frozen()
    b.frozen()
    if json.loads(LOCK.read_text()) != metadata():
        raise ValueError("Changed forecast")
    t = read(INDEX)
    if r.selections(t) != json.loads((ROUND / "picks.json").read_text()):
        raise ValueError("Changed picks")
    if not {MAIN, *COMPS} <= set(r.primary(t).rule):
        raise ValueError("Missing comparators")
    r.primary(t, r.OPEN)
    return t


def run(check):
    r.inputs.check_sources()
    t, bits = b.frozen()
    v, chem, order = r.inputs.study()
    y = r.fit.training(v)
    rep = vectors(t, bits, v)
    features = check_features(rep, v)
    z, audit = predictions(v, chem, y, order, rep)
    info = {
        "title": "Osteoporosis · using bone-forming cells with CellGemma",
        "endpoint": r.ENDPOINT + ".",
        "design": "Retrospective. Select five low formation warnings in a separate lab. Hold out related compounds.",
        "source": "research/treatment/current_v17/FORMATION_BRIDGE_PLAN.md",
    }
    for file, data in [
        (INDEX, z),
        (F / "features.csv.gz", features),
        (F / "training.csv", audit),
        (ROUND / "round.json", info),
        (ROUND / "picks.json", r.selections(z)),
    ]:
        publish(file, data, check)
    publish(LOCK, metadata(), check)
    frozen()
    print(len(z), len(r.selections(z)), "methods")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
