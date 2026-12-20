"""Hold out entire families within a single bone assay on 1,139 parents."""

import argparse
import json

import numpy as np
import pandas as pd

import mixture_rules as mix
import osteoblast_fit as b
from mixture_rules import m, s

ROOT = s.HERE / "within"
ROUND = s.ROOT.parent / "rounds/2026-12-20-same-assay"
META = ["key", "family", "fold", "fraction"]
FULL = "Mixture"
SIGNED = "Signed"
NOGEN = "Without generated"
NOCELL = "Without CellGemma"
ARMS = {FULL: [], SIGNED: [], NOGEN: m.CELL[-2:], NOCELL: m.CELL}
GROUPS = [
    m.LAB,
    m.FEATURES,
    m.CHEM,
    m.CELL,
    m.LAB[-2:],
    m.LAB[2:4],
    m.LAB[:2],
    m.CELL[1::2],
]
MAIN = FULL + " / " + m.MAIN


def design():
    a, v, registry = b.aligned()
    base, _ = b.study(a, v, registry)
    t = v[["key", "name", "family", "image", "rna", "count"]].copy()
    t["fold"] = b.r.assign(t, 1)
    order = np.random.default_rng(m.SEED + 2).permutation(np.unique(t.family))
    t["order"] = pd.Index(order).get_indexer(t.family)
    if (
        not t.key.is_unique
        or t.family.nunique() != 608
        or t.groupby("family").fold.nunique().max() != 1
    ):
        raise ValueError("Family overlap")
    x = np.arange(len(a), len(a) + len(t))
    out = m.Study(
        t.family.to_numpy(),
        t.fold.to_numpy(),
        t.order.to_numpy(),
        base.static[x],
        {j: k[np.ix_(x, x)] for j, k in base.kernels.items()},
        base.observed[x],
    )
    out.validate()
    return t, out


def fit_rows(study, train, y, test):
    if not np.isin(y, [0.0, 1.0]).all() or len(y) != len(train):
        raise ValueError("Training labels")
    x, z = study.data(train, y, test)
    ab = m.pairs(study.group[train], study.family[train], y)
    if len(ab[0]) == 0:
        raise ValueError("No training pairs")
    return x, z, ab


def phase(f):
    return list(ARMS) if f == 1 else [FULL, SIGNED]


def path(k, f, arm):
    return (
        ROOT / "fits" / f"held-{k}-pct-{int(f * 100)}-{arm.replace(' ', '-')}.json.gz"
    )


def predict(t, study, k, f, refit, check):
    tr, te = study.split(k, f)
    labels = s.table(b.ROOT / "outcomes.csv").set_index("key", verify_integrity=True)
    # Pass only the training slice to all fitting and selection code.
    y = labels.loc[t.key.iloc[tr], "warn"].to_numpy(float)
    x, z, ab = fit_rows(study, tr, y, te)
    values = dict(zip(m.FEATURES, z.T, strict=True))
    values[m.MEASURED] = z[:, 2:8].mean(1)
    values[m.MEAN] = z.mean(1)
    values[m.FITTED] = m.linear(x, y, z)
    values["Availability"] = m.linear(study.observed[tr], y, study.observed[te])
    values["Random order"] = np.random.default_rng(m.SEED + k + 3).random(len(te))
    diag = []
    weights = []
    meta = {
        "fraction": f,
        "fold": k,
        "training": t.key.iloc[tr].tolist(),
        "held": t.key.iloc[te].tolist(),
        "response": mix.digest(y),
    }
    for arm in phase(f):
        rules, report = mix.search(
            x,
            ab,
            z,
            path(k, f, arm),
            m.FEATURES,
            GROUPS,
            ARMS[arm],
            meta,
            refit,
            check,
            signed=arm == SIGNED,
        )
        for name, w in rules.items():
            values[arm + " / " + name] = z @ w
            weights.append(
                dict(
                    arm=arm,
                    rule=name,
                    fraction=f,
                    fold=k,
                    **dict(zip(m.FEATURES, w, strict=True)),
                )
            )
        if len(report):
            diag.append(
                report.assign(
                    fold=k,
                    fraction=f,
                    arm=arm,
                    n=len(y),
                    warnings=int(y.sum()),
                    pairs=len(ab[0]),
                )
            )
    scores = pd.DataFrame(values)
    if not np.isfinite(scores.to_numpy()).all():
        raise ValueError("Missing score")
    result = pd.concat(
        [t.iloc[te][META[:3]].reset_index(drop=True), scores], axis=1
    ).assign(fraction=f)
    print(
        "Held",
        k,
        "training",
        f,
        len(y),
        int(y.sum()),
        len(ab[0]),
        len(scores),
        flush=True,
    )
    return result, pd.DataFrame(weights), pd.concat(diag, ignore_index=True)


def rules(v):
    return [name for name in v if name not in META and v[name].notna().all()]


def board(t, pred):
    rows = []
    for f, v in pred.groupby("fraction"):
        if not v.key.is_unique or set(v.key) != set(t.key):
            raise ValueError("Coverage")
        for name in rules(v):
            a = (
                v.sort_values(["fold", name, "key"], ascending=[True, False, True])
                .groupby("fold")
                .head(5)
            )
            if len(a) != 20:
                raise ValueError("Unequal selections")
            rows.append(
                pd.DataFrame(
                    {
                        "id": a.key,
                        "rank": a.groupby("fold").cumcount() + 1,
                        "fold": a.fold,
                        "fraction": f,
                        "score": a[name],
                        "rule": name,
                    }
                )
            )
    out = pd.concat(rows, ignore_index=True)
    return out, {k: a.id.tolist() for k, a in out[out.fraction == 1].groupby("rule")}


def receipt():
    paths = (
        [
            ROOT / f
            for f in [
                "scores.csv.gz",
                "samples.csv",
                "training.csv",
                "weights.csv.gz",
                "choices.csv.gz",
            ]
        ]
        + [
            s.HERE / f
            for f in [
                "within_fit.py",
                "mixture_rules.py",
                "WITHIN_PLAN.md",
                "warning_model.py",
                "osteoblast_fit.py",
                "osteoblasts/outcomes.csv",
                "osteoblasts/lock.json",
            ]
        ]
        + [ROUND / x for x in ["picks.json", "round.json"]]
    )
    files = [path(k, f, arm) for f in m.FRACTIONS for k in range(4) for arm in phase(f)]
    if set(files) != set((ROOT / "fits").glob("*.json.gz")):
        raise ValueError("Proposal files")
    return {str(f.relative_to(s.ROOT.parent)): s.stamp(f) for f in paths + files}


def frozen():
    if receipt() != json.loads((ROOT / "lock.json").read_text()):
        raise ValueError("Frozen scores changed")
    return tuple(
        s.table(ROOT / f) for f in ["samples.csv", "scores.csv.gz", "choices.csv.gz"]
    )


def run(groups, refit, check):
    t, study = design()
    rows = [
        predict(t, study, k, f, refit, check)
        for f in m.FRACTIONS
        for k in groups or range(4)
    ]
    if groups:
        return
    z, w, g = [pd.concat(a, ignore_index=True) for a in zip(*rows, strict=True)]
    a, p = board(t, z)
    info = {
        "title": "Can a low reading be predicted in the same bone test?",
        "design": "Internal check after the external comparison. Train with separate chemical families. Five slots per group.",
        "endpoint": "Flag more than 30% inhibition of an osteoblast cell line ATP signal. A warning needs independent follow-up.",
        "source": "research/treatment/current_v17/WITHIN_PLAN.md",
    }
    for file, table in [
        (ROOT / "samples.csv", t),
        (ROOT / "scores.csv.gz", z),
        (ROOT / "training.csv", g),
        (ROOT / "weights.csv.gz", w),
        (ROOT / "choices.csv.gz", a),
        (ROUND / "picks.json", p),
        (ROUND / "round.json", info),
    ]:
        s.save(file, table, check)
    s.save(ROOT / "lock.json", receipt(), check)
    frozen()
    print(len(p), "lists", len(g), "proposal sets", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--groups", type=int, nargs="+", choices=range(4))
    p.add_argument("--refit", action="store_true")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
