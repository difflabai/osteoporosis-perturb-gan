"""Transport 79 training examples to unrelated compounds. No target outcomes."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

import osteoblast_forward as fw
import osteoblast_inputs as lab
import repeat_fit as r
import text_fit as tf
from osteoblast_data import ROOT, cr
from osteoblast_inputs import LAB
from repeat_fit import fit, m, s

ROUND = s.ROOT.parent / "rounds/2026-12-20-osteoblast"
FITS = ROOT / "fits"
ARMS = {**r.ARMS, "reference": 16, "prefix": 16}
N = 20
PATIENT = "Research only. A hit identifies a warning in the assay."
LABELS = {
    "all": "All inputs",
    "without generated profile": "No generated profile",
    "without CellGemma": "No CellGemma",
    "reference": "Reference profile",
    "prefix": "Drug text",
}
RULES = {name: name if name != m.FITTED else "Ridge" for name in r.RULES}
DENOMINATOR = 79


def reference(v, p, b):
    d = cr.drug_vectors(p, b, v)
    a = p[p.state.eq(cr.cd.BASE)]
    if list(a.key) != ["blank", *v.key]:
        raise ValueError("Missing blank")
    both = cr.unpack(b[a.index]).astype(float)
    h = both[1:] - both[0]
    d[cr.cd.BASE] = h[:, 1]
    d["prefix"] = h[:, 0]
    return d


def link(v, source, t):
    old, _, _ = cr.inputs.study()
    p, b = cr.cf.frozen()
    measured = reference(old, p, b)
    dest, q, z = fw.stored()
    if list(old[old.test].key) != list(source.key) or list(dest.key) != list(v.key):
        raise ValueError("Drug join")
    new = reference(v, q, z)
    sims = {}
    stat = np.full((len(t), 16), np.nan)
    for j, k in enumerate(cr.cd.CONTEXTS):
        a = np.vstack([measured[k][old.test], new[k]])
        stat[:, 8 + 2 * j] = np.linalg.norm(a, axis=1)
        sims[9 + 2 * j] = cr.roster.kernels.cosine(a)
    x = measured["prefix"][old.test]
    controls = s.table(tf.ROOT / "controls.csv")
    np.testing.assert_array_equal(np.linalg.norm(x, axis=1), controls.prefix_norm)
    if list(controls.key) != list(source.key):
        raise ValueError("Prefix alignment")
    return stat, sims, np.vstack([x, new["prefix"]])


def signals(source, v, stat, sims):
    n = len(source)
    for a, start in [(source, 0), (v, n)]:
        stat[start : start + len(a), 2:4] = a[["length", "cosine"]].to_numpy(float)
        stat[start : start + len(a), 6:8] = -a[["low", "high"]].to_numpy(float)

    def image(path, t):
        return (
            s.table(path / "jump.csv.gz")
            .set_index("jump", verify_integrity=True)
            .reindex(t.jump)
        )

    a = image(s.IN, source)
    b = image(LAB, v)
    c = (
        s.read(s.WIDE / "vectors.csv.gz")
        .query('pool=="near"')
        .drop(columns="pool")
        .set_index("key", verify_integrity=True)
        .reindex(source.key)
    )
    d = (
        s.table(LAB / "vectors.csv.gz")
        .set_index("key", verify_integrity=True)
        .reindex(v.key)
    )
    for j, k, g, h, num in [(4, "image", a, b, 737), (5, "rna", c, d, 978)]:
        if not g.columns.equals(h.columns) or g.shape[1] != num:
            raise ValueError("Column mismatch")
        vals = np.vstack([g.to_numpy(float), h.to_numpy(float)])
        ok = np.r_[source[k].to_numpy(bool), v[k].to_numpy(bool)]
        if not np.isfinite(vals[ok]).all() or not np.isnan(vals[~ok]).all():
            raise ValueError("Missing measurement changed")
        if j == 4:
            np.testing.assert_allclose(
                np.linalg.norm(vals, axis=1), stat[:, 2], rtol=1e-11, equal_nan=True
            )
        sims[j] = cr.roster.kernels.cosine(np.nan_to_num(vals))
        np.testing.assert_array_equal(np.diag(sims[j]) > 0, ok)


def aligned():
    a = s.frozen()
    v = lab.frozen()
    registry = s.table(ROOT / "families.csv")
    x = registry.set_index("key", verify_integrity=True)
    if (
        len(a) != DENOMINATOR
        or len(v) != 1139
        or not x.loc[a.key, "train"].all()
        or x.loc[v.key, "train"].any()
    ):
        raise ValueError("Training or test membership")
    if set(x.loc[a.key, "family"]) & set(x.loc[v.key, "family"]) or not np.array_equal(
        x.loc[v.key, "family"], v.family
    ):
        raise ValueError("Family overlaps training set")
    return a, v, registry


def study(a, v, registry):
    # Keep original training-fold assignments. The placeholder values for external
    # rows are never considered by split() or the inner cross-validation.
    external = pd.DataFrame(
        {
            "key": v.key,
            "family": "out-" + v.family,
            "fold": 0,
            "order": pd.factorize(v.family, sort=True)[0] + a.order.max() + 1,
        }
    )
    t = pd.concat([a[external.columns], external], ignore_index=True)
    if not t.key.is_unique:
        raise ValueError("Repeated parent")
    z, _ = cr.roster.chemistry(registry)
    ix = pd.Index(registry.key).get_indexer(t.key)
    if min(ix) < 0:
        raise ValueError("Lost parent")
    stat, sims, prefix = link(v, a, t)
    sims[1] = z[np.ix_(ix, ix)]
    signals(a, v, stat, sims)
    obs = np.vstack(
        [
            np.column_stack([part.image, part.rna, part.low.notna(), part.high.notna()])
            for part in [a, v]
        ]
    ).astype(float)
    design = m.Study(
        t.family.to_numpy(), t.fold.to_numpy(), t.order.to_numpy(), stat, sims, obs
    )
    design.validate()
    base = fit.study(a)
    n = len(a)
    for name in ("family", "group", "order", "static", "observed"):
        np.testing.assert_array_equal(getattr(base, name), getattr(design, name)[:n])
    for k, K in base.kernels.items():
        np.testing.assert_allclose(K, sims[k][:n, :n], atol=1e-13, rtol=0)
    return design, prefix


def split(a, v, fraction):
    if fraction not in m.FRACTIONS or len(a) != DENOMINATOR:
        raise ValueError("Wrong training size")
    keep = np.zeros(len(a), bool)
    for group, part in a.groupby("fold"):
        order = np.unique(part.order)
        end = order[int(np.ceil(fraction * len(order))) - 1]
        keep |= a.fold.eq(group).to_numpy() & a.order.le(end).to_numpy()
    tr = np.flatnonzero(keep)
    te = np.arange(len(v)) + len(a)
    if (
        set(a.fold.iloc[tr]) != set(range(s.SPLITS))
        or not len(tr)
        or not len(te)
        or max(tr) >= min(te)
    ):
        raise ValueError("Split error")
    return tr, te


def title(arm, rule):
    return RULES[rule] + " · " + LABELS[arm]


def archive(arm, f):
    return FITS / f"{list(ARMS).index(arm)}-{int(f * 100)}.json.gz"


def fit_arm(study, arm, f, x, y, z, pairs, tr, te, keys, refit, check):
    path = archive(arm, f)
    fresh = refit and (check or not path.exists())
    log = None if fresh else json.loads(gzip.decompress(path.read_bytes()))
    w, audit = m.search(x, pairs, r.model(log, fresh))
    audit.update(
        arm=arm,
        fraction=f,
        training=keys,
        ranks=hashlib.sha256(np.vstack([x, z]).astype("<f8").tobytes()).hexdigest(),
    )
    s.save(path, audit, check or not fresh)
    if len(audit["runs"]) != 2 or any(
        run["status"] != "completed" for run in audit["runs"]
    ):
        raise RuntimeError("Incomplete proposal fit")
    scores = {rule: z @ weights for rule, weights in w.items()}
    n = ARMS[arm]
    scores[m.FITTED] = m.linear(x[:, :n], y, z[:, :n])
    scores["Average"] = z[:, :n].mean(1)
    scores["Negative average"] = -scores["Average"]
    if set(scores) != set(RULES) or not all(
        np.isfinite(w).all() for w in scores.values()
    ):
        raise ValueError("Incomplete rules")
    params = pd.DataFrame.from_dict(
        w, orient="index", columns=["w" + str(i + 1) for i in range(16)]
    )
    return {title(arm, name): scores[name] for name in r.RULES}, params.rename_axis(
        "rule"
    ).reset_index().assign(arm=arm, fraction=f)


def one(a, v, study, prefix, f, refit, check):
    tr, te = split(a, v, f)
    keys = a.key.iloc[tr]
    y = fit.labels(keys)
    if f == 1 and (len(y) != 79 or y.sum() != 13):
        raise ValueError("Training outcomes")
    if not np.isin(y, [0, 1]).all():
        raise ValueError("Unresolved training label")
    pairs = m.pairs(study.group[tr], study.family[tr], y)
    if not len(pairs[0]):
        raise ValueError("Need training pairs")
    u, b = study.data(tr, y, te)
    scores = dict(zip(m.FEATURES, b.T, strict=True))
    scores[m.MEASURED] = b[:, 2:8].mean(1)
    scores["Chemistry only"] = m.linear(u[:, :2], y, b[:, :2])
    scores["Availability only"] = m.linear(study.observed[tr], y, study.observed[te])
    scores["Random order"] = np.random.default_rng(m.SEED + 1).uniform(-1, 1, len(te))
    weights = []
    for arm, n in ARMS.items():
        if arm in r.ARMS:
            x, z = r.reduce(u, b, n)
        else:
            x, z = tf.features(study, tr, y, te, arm, None, prefix)
            np.testing.assert_array_equal(x[:, :8], u[:, :8])
            np.testing.assert_array_equal(z[:, :8], b[:, :8])
            if arm == "reference":
                np.testing.assert_array_equal(x[:, 8:], np.tile(u[:, 8:10], 4))
                np.testing.assert_array_equal(z[:, 8:], np.tile(b[:, 8:10], 4))
        block, params = fit_arm(
            study, arm, f, x, y, z, pairs, tr, te, keys.tolist(), refit, check
        )
        weights.append(params)
        scores.update(block)
        print(f, arm, len(y), len(te), flush=True)
    frame = pd.DataFrame(scores)
    if not np.isfinite(frame).all().all() or frame.shape != (len(te), 70):
        raise ValueError("Incomplete predictions")
    meta = {
        "fraction": f,
        "compounds": len(tr),
        "families": a.family.iloc[tr].nunique(),
        "warnings": int(y.sum()),
        "pairs": len(pairs[0]),
    }
    return (
        frame.assign(key=v.key, fraction=f),
        pd.concat(weights, ignore_index=True),
        meta,
    )


def order(z, v):
    if set(z.fraction) != set(m.FRACTIONS) or z.duplicated(["key", "fraction"]).any():
        raise ValueError("Missing fraction")
    table = []
    labels = (v.name + " (" + v.key + ")").set_axis(v.key)
    for f, a in z.groupby("fraction"):
        if list(a.key) != list(v.key):
            raise ValueError("Prediction order")
        for name in z.columns.drop(["key", "fraction"]):
            top = a.sort_values([name, "key"], ascending=[False, True]).head(N)
            if len(top) != N or not top.key.is_unique:
                raise ValueError("Wrong budget")
            table.append(
                pd.DataFrame(
                    {
                        "fraction": f,
                        "rule": name,
                        "key": top.key,
                        "id": top.key.map(labels),
                        "rank": range(1, N + 1),
                        "score": top[name],
                    }
                )
            )
    out = pd.concat(table, ignore_index=True)
    if out.isna().any().any():
        raise ValueError("Missing choice")
    picks = {k: b.id.tolist() for k, b in out[out.fraction.eq(1)].groupby("rule")}
    return out, picks


def lock():
    files = [archive(arm, f) for arm in ARMS for f in m.FRACTIONS]
    if set(files) != set(FITS.glob("*.json.gz")):
        raise ValueError("Missing model")
    files.extend(
        ROOT / k
        for k in (
            "inputs.json",
            "inference.json",
            "scores.csv.gz",
            "weights.csv",
            "training.csv",
            "choices.csv.gz",
        )
    )
    files.extend(
        [
            s.OUT / "inputs.json",
            s.WIDE / "outcomes.csv",
            LAB / "inputs.json",
            ROUND / "round.json",
            ROUND / "picks.json",
        ]
    )
    files.extend(
        s.HERE / f
        for f in [
            "osteoblast_fit.py",
            "warning_model.py",
            "warning_fit.py",
            "repeat_fit.py",
            "text_fit.py",
            "context_rank.py",
        ]
    )
    return {
        "files": {str(f.relative_to(s.ROOT.parent)): s.stamp(f) for f in files},
        "proposal": s.stamp(Path(fit.pg.__file__)),
        "release": fit.pg.RELEASE,
        "wheel": fit.pg.WHEEL,
    }


def frozen():
    a, v, _ = aligned()
    fw.stored()
    if json.loads((ROOT / "lock.json").read_text()) != lock():
        raise ValueError("Changed fits")
    z = s.table(ROOT / "scores.csv.gz")
    top, picks = order(z, v)
    pd.testing.assert_frame_equal(
        s.table(ROOT / "choices.csv.gz"), top, check_exact=True
    )
    if json.loads((ROUND / "picks.json").read_text()) != picks:
        raise ValueError("Changed lists")
    return a, v, z, top


def run(refit, check, only):
    if (
        fit.pg.RELEASE != "0.19.0"
        or fit.pg.SEEDS != m.SEEDS
        or fit.pg.STEPS[-1] != 1200
    ):
        raise ValueError("Wrong release or optimizer")
    a, v, registry = aligned()
    design, p = study(a, v, registry)
    out = [one(a, v, design, p, f, refit, check) for f in only or m.FRACTIONS]
    if only:
        return
    scores, weights, meta = zip(*out, strict=True)
    z = pd.concat(scores, ignore_index=True)
    top, picks = order(z, v)
    info = {
        "title": "Osteoporosis · can the warning travel to another lab?",
        "design": "Train on 79 compounds. Use 20 places among 1,139 members of unrelated chemical families.",
        "endpoint": "More than 30% inhibition of a bone cell ATP signal at 2.5 µM in 48 hours. "
        + PATIENT,
        "source": "research/treatment/current_v17/OSTEOBLAST_PLAN.md",
    }
    for path, t in [
        (ROOT / "scores.csv.gz", z),
        (ROOT / "weights.csv", pd.concat(weights, ignore_index=True)),
        (ROOT / "training.csv", pd.DataFrame(meta)),
        (ROOT / "choices.csv.gz", top),
        (ROUND / "round.json", info),
        (ROUND / "picks.json", picks),
    ]:
        s.save(path, t, check)
    s.save(ROOT / "lock.json", lock(), check)
    frozen()
    print(len(z) * len(picks), "scores", len(picks), "lists", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--refit", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--only", nargs="+", type=float, choices=m.FRACTIONS)
    a = p.parse_args()
    run(a.refit, a.check, a.only)
