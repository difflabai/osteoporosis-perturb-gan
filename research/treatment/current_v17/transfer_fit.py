"""Train on airway or neuron warnings before evaluating the bone screen."""

import argparse
import gzip
import hashlib
import json
from dataclasses import replace

import numpy as np
import pandas as pd
from scipy.stats import rankdata

import osteoblast_fit as b
import transfer_data as td
from osteoblast_fit import fit, m, s
from transfer_data import ROOT, ROUND

FITS = ROOT / "fits"
STUDIES = ("air", "atp")
PAIRS = (2, 3)
MASKS = {
    "all": [],
    "without other cells": [2, 3],
    "without CellGemma": list(range(8, 16)),
    "without generated": [14, 15],
    "without either": [2, 3, *range(8, 16)],
}
METHODS = [
    m.MAIN,
    *m.SEPARATE,
    "Original best",
    "Example mean",
    "Local search",
    "Random search",
    "Ridge",
    "Average",
    "Reversed average",
]
AIR = "Airway growth"
ATP = "Neuron ATP"
MEAN = "Two measurements"
CELL = "Neuron survival"
DIRECT = [
    AIR,
    ATP,
    MEAN,
    "Airway donor 1",
    "Airway donor 2",
    "Neuron network",
    CELL,
    "Count at 3.33",
    "Count at 10",
    "Counts",
]
PRIOR = [
    b.title(a, k) for a in ["all", "reference"] for k in [m.MAIN, "Negative average"]
]
AUGMENT = ["Half on measurements", "One third on model"]
N = s.SPLITS * m.N
COMBINED = "both"


def pct(x):
    """Midpoints of the eCDF jumps, returning 0.5 when no value is available."""
    z = np.asarray(x, float)
    keep = np.isfinite(z)
    out = np.full(z.shape, 0.5)
    if keep.any():
        out[keep] = (rankdata(z[keep]) - 0.5) / keep.sum()
    return out


def direct(t, prior):
    cols = ["air", "atp", "donor1", "donor2a", "earlier_net", "survival", "low", "high"]
    out = {
        k: pct(-t[col].to_numpy())
        for k, col in zip([AIR, ATP, *DIRECT[3:-1]], cols, strict=True)
    }
    out[MEAN] = (out[AIR] + out[ATP]) / 2
    out["Counts"] = (out["Count at 3.33"] + out["Count at 10"]) / 2
    p = prior[prior.fraction.eq(1)].set_index("key", verify_integrity=True).loc[t.key]
    for key in PRIOR:
        out["79 examples / " + key] = p[key].to_numpy()
    out["Random"] = np.random.default_rng(td.SEED + 1).uniform(0, 1, len(t))
    return out


def designs(a, v, reg, t):
    full, _ = b.study(a, v, reg)
    ix = pd.Index(v.key).get_indexer(t.key)
    if min(ix) < 0 or not np.array_equal(t.family, v.family.iloc[ix]):
        raise ValueError("Missing match")
    ix = ix + len(a)
    kernels = {j: k[np.ix_(ix, ix)] for j, k in full.kernels.items()}
    panel = m.Study(
        t.family.to_numpy(),
        t.fold.to_numpy(),
        t.order.to_numpy(),
        full.static[ix],
        kernels,
        full.observed[ix],
    )
    panel.validate()
    return {study: substitute(panel, t, study) for study in STUDIES}


def substitute(panel, t, study):
    source = {"air": ["atp", "survival"], "atp": td.BASE}[study]
    stat = panel.static.copy()
    stat[:, PAIRS] = -t[source].to_numpy(float)
    if not np.isfinite(stat[:, 2]).all():
        raise ValueError("Missing other-lab measurement")
    updated = replace(panel, static=stat)
    updated.validate()
    return updated


def title(origin, arm, method):
    if method not in METHODS or arm not in MASKS:
        raise ValueError("Unknown method")
    prefix = {COMBINED: "", "air": "Airway / ", "atp": "Neuron / "}[origin]
    return prefix + method + (" · " + arm if arm != "all" else "")


def path(origin, k, f, arm):
    return FITS / f"{origin}-{k}-{int(100 * f)}-{list(MASKS).index(arm)}.json.gz"


def search(x, z, y, pairs, file, meta, refit, check):
    fresh = refit and (check or not file.exists())
    log = None if fresh else json.loads(gzip.decompress(file.read_bytes()))
    pref, audit = m.search(x, pairs, b.r.model(log, fresh))
    audit.update(
        meta=meta,
        source=s.stamp(ROOT / "inputs.json"),
        features=hashlib.sha256(np.vstack([x, z]).astype("<f8").tobytes()).hexdigest(),
    )
    s.save(file, audit, check or not fresh)
    if (
        not pairs[0].size
        or len(audit["runs"]) != 2
        or not all(v["status"] == "completed" for v in audit["runs"])
    ):
        raise RuntimeError("Incomplete training")
    # Relative to the training reference for this question, this fold and this arm.
    both = np.vstack([x, z])
    values = {key: both @ w for key, w in pref.items()}
    values["Ridge"] = m.linear(x, y, both)
    keep = np.setdiff1d(np.arange(16), MASKS[meta["inputs"]])
    values["Average"] = both[:, keep].mean(axis=1)
    values["Reversed average"] = -values["Average"]
    if set(values) != set(METHODS):
        raise ValueError("Incomplete predictions")
    q = np.column_stack([values[name] for name in METHODS])
    if not np.isfinite(q).all():
        raise ValueError("Nonfinite scores")
    ranked = (1 + m.midrank(q[: len(y)], q[len(y) :])) / 2
    return dict(zip(METHODS, ranked.T, strict=True)), pref


def one(t, study, origin, k, f, refit, check):
    tr, te = study.split(k, f)
    y = t[origin + "_warn"].iloc[tr].to_numpy(float)
    if set(t.family.iloc[tr]) & set(t.family.iloc[te]) or not np.array_equal(
        te, np.flatnonzero(t.fold == k)
    ):
        raise ValueError("Improper holdout")
    if not np.isin(y, [0, 1]).all():
        raise ValueError("Unresolved training target")
    u, v = study.data(tr, y, te)
    ab = m.pairs(study.group[tr], study.family[tr], y)
    weights = []
    scores = {}
    history = {
        "fold": k,
        "source": origin,
        "fraction": f,
        "n": len(tr),
        "families": t.family.iloc[tr].nunique(),
        "warnings": int(y.sum()),
        "pairs": len(ab[0]),
    }
    for arm, idx in MASKS.items():
        x = u.copy()
        z = v.copy()
        x[:, idx] = 0
        z[:, idx] = 0
        file = path(origin, k, f, arm)
        meta = dict(
            **history,
            inputs=arm,
            training=t.key.iloc[tr].tolist(),
            test=t.key.iloc[te].tolist(),
        )
        q, pref = search(x, z, y, ab, file, meta, refit, check)
        scores.update({title(origin, arm, meth): q[meth] for meth in METHODS})
        w = (
            pd.DataFrame.from_dict(
                pref, orient="index", columns=[f"w{j + 1}" for j in range(16)]
            )
            .rename_axis("method")
            .reset_index()
        )
        weights.append(w.assign(origin=origin, fold=k, fraction=f, arm=arm))
    print(origin, k, f, len(tr), int(y.sum()), len(ab[0]), flush=True)
    return (
        pd.DataFrame(scores, index=te),
        pd.concat(weights, ignore_index=True),
        history,
    )


def assemble(t, frames, baseline, f):
    arrays = [pd.concat(frames[src]).sort_index() for src in STUDIES]
    for data in arrays:
        if not np.array_equal(data.index, t.index):
            raise ValueError("Wrong target order")
    z = pd.concat(arrays, axis=1)
    out = dict(baseline)
    for arm in MASKS:
        for method in METHODS:
            cols = [title(origin, arm, method) for origin in STUDIES]
            out[title(COMBINED, arm, method)] = z[cols].mean(axis=1)
    out[AUGMENT[0]] = (out[MEAN] + out[m.MAIN]) / 2
    out[AUGMENT[1]] = (2 * out[MEAN] + out[m.MAIN]) / 3
    data = pd.concat([pd.DataFrame(out), z], axis=1)
    if (
        not data.columns.is_unique
        or not np.isfinite(data).all().all()
        or len(data.columns) != 167
    ):
        raise ValueError("Lost scores")
    return data.assign(key=t.key, fold=t.fold, fraction=f)


def rules(z):
    return z.columns.drop(["key", "fold", "fraction"]).tolist()


def select(z, t):
    if set(z.fraction) != set(m.FRACTIONS) or z.duplicated(["key", "fraction"]).any():
        raise ValueError("Fractions")
    labels = (t.name + " (" + t.key + ")").set_axis(t.key)
    top = []
    for f, a in z.groupby("fraction"):
        if list(t.key) != list(a.key) or not np.array_equal(t.fold, a.fold):
            raise ValueError("Roster alignment")
        for name in rules(z):
            want = (
                a.sort_values(["fold", name, "key"], ascending=[True, False, True])
                .groupby("fold")
                .head(m.N)
            )
            if len(want) != N or not want.key.is_unique:
                raise ValueError("Wrong budget")
            top.append(
                pd.DataFrame(
                    {
                        "fraction": f,
                        "rule": name,
                        "fold": want.fold,
                        "key": want.key,
                        "id": want.key.map(labels),
                        "rank": want.groupby("fold").cumcount() + 1,
                        "score": want[name],
                    }
                )
            )
    choices = pd.concat(top, ignore_index=True)
    if choices.isna().any().any():
        raise ValueError("Missing ID")
    picks = {
        name: w.id.tolist()
        for name, w in choices[choices.fraction.eq(1)].groupby("rule")
    }
    return choices, picks


def lock():
    files = [
        path(src, k, f, arm)
        for src in STUDIES
        for k in range(s.SPLITS)
        for f in m.FRACTIONS
        for arm in MASKS
    ]
    if set(files) != set(FITS.glob("*.json.gz")):
        raise ValueError("Missing fit")
    files.extend(
        [
            ROOT / k
            for k in (
                "inputs.json",
                "scores.csv.gz",
                "weights.csv.gz",
                "training.csv",
                "choices.csv.gz",
            )
        ]
    )
    files.extend(
        [
            s.HERE / "transfer_fit.py",
            b.ROOT / "lock.json",
            ROUND / "round.json",
            ROUND / "picks.json",
        ]
    )
    return {str(f.relative_to(s.ROOT.parent)): s.stamp(f) for f in files}


def frozen():
    t = td.frozen()
    if json.loads((ROOT / "lock.json").read_text()) != lock():
        raise ValueError("Changed transfer")
    z = s.table(ROOT / "scores.csv.gz")
    top, picks = select(z, t)
    pd.testing.assert_frame_equal(
        s.table(ROOT / "choices.csv.gz"), top, check_exact=True
    )
    if json.loads((ROUND / "picks.json").read_text()) != picks:
        raise ValueError("Changed lists")
    return t, z, top


def run(groups, refit, check):
    if (
        fit.pg.RELEASE != "0.19.0"
        or fit.pg.SEEDS != m.SEEDS
        or fit.pg.STEPS[-1] != 1200
    ):
        raise ValueError("Wrong release")
    t = td.frozen()
    a, v, reg = b.aligned()
    models = designs(a, v, reg, t)
    if not groups:
        _, _, prior, _ = b.frozen()
        baseline = direct(t, prior)
    tables = []
    weights = []
    training = []
    for f in m.FRACTIONS:
        frames = {src: [] for src in STUDIES}
        for k in groups or range(s.SPLITS):
            for src in STUDIES:
                df, w, meta = one(t, models[src], src, k, f, refit, check)
                frames[src].append(df)
                weights.append(w)
                training.append(meta)
        if not groups:
            tables.append(assemble(t, frames, baseline, f))
    if groups:
        return
    z = pd.concat(tables, ignore_index=True)
    top, picks = select(z, t)
    info = {
        "title": "Three labs · do low readings travel across tissues?",
        "design": "Retrospective. Five per held chemical group among the same 587 compounds, no bone outcomes for training.",
        "endpoint": "A correct warning means over 30% inhibition of an osteoblast ATP signal at 2.5 µM after 48 hours. No patient outcome.",
        "source": "research/treatment/current_v17/TRANSFER_PLAN.md",
    }
    for k, d in [
        (ROOT / "scores.csv.gz", z),
        (ROOT / "weights.csv.gz", pd.concat(weights, ignore_index=True)),
        (ROOT / "training.csv", pd.DataFrame(training)),
        (ROOT / "choices.csv.gz", top),
        (ROUND / "round.json", info),
        (ROUND / "picks.json", picks),
    ]:
        s.save(k, d, check)
    s.save(ROOT / "lock.json", lock(), check)
    frozen()
    print(len(z) * len(picks), "scores", len(picks), "lists", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--groups", nargs="+", type=int, choices=range(s.SPLITS))
    p.add_argument("--refit", action="store_true")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.groups, a.refit, a.check)
