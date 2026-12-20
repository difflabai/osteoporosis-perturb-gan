"""Check for array processing differences before trusting bone-density scores."""

import argparse
import gzip
import re
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.decomposition import PCA
from sklearn.metrics import roc_auc_score

import blood_axes as ba
import blood_data as bd
import blood_fit as bf
import blood_subsets as bs
import blood_validate as valid
from v17 import HERE, SEEDS

PLAN = "b1ef9c27d7d9fef26a639cd155ed1a26eb279b25"
N = 56815
ROOT = bd.B / "controls"
MODELS = ROOT / "models"
TAGS = {"hybridization": r"(?:bio[B-D]|cre)", "other": r"(?:dap|lys|phe|thr)"}
REPS = 1999


def arrays(g, n):
    if n not in (N, 7158):
        raise ValueError("Unplanned source")
    with gzip.open(g / bd.archive(n), "rt") as f:
        meta = bd.records(f)
        x = pd.read_csv(
            f, sep="\t", index_col=0, comment="!", float_precision="round_trip"
        )
    if not x.columns.equals(meta.index):
        raise ValueError("Unaligned samples")
    if n == 7158:
        x = np.log2(x.clip(lower=1))
    result = {}
    for tag, pattern in TAGS.items():
        labels = [
            s
            for s in x.index
            if s.startswith("AFFX-") and re.search(pattern, s, re.IGNORECASE)
        ]
        if not labels or any(("hum" in k.lower() or "hs" in k.lower()) for k in labels):
            raise ValueError("Wrong array controls")
        result[tag] = x.loc[labels].T
    if not set(result["hybridization"]).isdisjoint(result["other"]):
        raise ValueError("Overlap")
    return meta, result


def standardize(c, tr):
    mean = c[tr].mean(0)
    scale = c[tr].std(0)
    return (c - mean) / np.where(scale > 1e-10, scale, 1)


def adjust(x, controls, tr):
    scaled = standardize(controls, tr)
    pc = PCA(n_components=2, svd_solver="full").fit(scaled[tr])
    xx = pc.transform(scaled)
    slopes = np.linalg.lstsq(xx[tr], x[tr] - x[tr].mean(0), rcond=None)[0]
    return x - xx @ slopes


def source(g, folder):
    x, y, genes = bd.load_training(folder, N)
    meta, t = arrays(g, N)
    labels = bd.training(N, meta)
    np.testing.assert_array_equal(y, labels)
    control = t["hybridization"].loc[labels.index].to_numpy()
    if not np.isfinite(control).all():
        raise ValueError("Missing control")
    for i, size, tr, te in bf.subsets(y, N):
        if size != "full":
            continue
        adjusted = adjust(x, control, tr)
        name = bf.fold(N, i, "control_adjusted")
        sp = bf.space(adjusted, y, genes, tr, te, name)
        yield x, adjusted, y, genes, i, tr, te, sp


def train(g, folder, seed, check, resume):
    bf.eligible()
    MODELS.mkdir(parents=True, exist_ok=True)
    for *_, sp in source(g, folder):
        path = MODELS / bf.path(sp.name, seed).name
        if resume and path.exists():
            with np.load(path, allow_pickle=False) as prev:
                bf.verify(prev, sp.name, seed, sp.signature())
            continue
        state = bf.fit(sp, seed)
        status = bf.verify(state, sp.name, seed, sp.signature())
        if check:
            with np.load(path, allow_pickle=False) as z:
                if set(state) != set(z.files) or any(
                    v.dtype != z[k].dtype
                    or v.shape != z[k].shape
                    or v.tobytes() != z[k].tobytes()
                    for k, v in state.items()
                ):
                    raise ValueError("Refit differs")
        else:
            tmp = path.with_suffix(".tmp")
            with tmp.open("wb") as f:
                np.savez_compressed(f, **state)
            tmp.replace(path)
        print(sp.name, seed, status, flush=True)


def lock(g, folder, check):
    bf.eligible()
    files = {}
    for *_, sp in source(g, folder):
        for seed in SEEDS:
            path = MODELS / bf.path(sp.name, seed).name
            with np.load(path, allow_pickle=False) as z:
                status = bf.verify(z, sp.name, seed, sp.signature())
            files[path.name] = {
                "status": status,
                "training": sp.signature(),
                "sha256": bd.cd.stamp(path),
            }
    if len(files) != 6:
        raise ValueError("Missing seed")
    bd.publish(
        "controls/lock.json",
        {
            "models": files,
            "plan": PLAN,
            "hashes": {
                k: bd.cd.stamp(HERE / k)
                for k in [
                    "blood_controls.py",
                    "BLOOD_FOLLOWUP.md",
                    "blood/models.json",
                    "blood/subsets/lock.json",
                ]
            },
        },
        check,
    )
    print("Verified", len(files), "control-adjusted fits")


def diagnose(c, y, parts):
    rng = np.random.default_rng(bd.SEED)
    labels = np.tile(y, (REPS + 1, 1))
    for _, te in parts:
        labels[1:, te] = rng.permuted(labels[1:, te], axis=1)
    values = []
    scores = []
    for tr, te in parts:
        scaled = standardize(c, tr)
        a = labels[:, tr]
        count = a.sum(1, keepdims=True)
        weight = a / count - (1 - a) / (len(tr) - count)
        predictions = (weight @ scaled[tr]) @ scaled[te].T
        scores.append(predictions[0])
        rank = rankdata(predictions, axis=1)
        b = labels[:, te]
        total = b.sum(1)
        auc = ((b * rank).sum(1) - total * (total + 1) / 2) / (
            total * (len(te) - total)
        )
        for i in range(3):
            np.testing.assert_allclose(auc[i], roc_auc_score(b[i], predictions[i]))
        values.append(auc)
    all_scores = np.mean(values, axis=0)
    count = int((all_scores[1:] >= all_scores[0] - 1e-12).sum())
    return {
        "auc": all_scores[0],
        "n": len(y),
        "probes": c.shape[1],
        "label_shuffles": REPS,
        "at_least": count,
        "p": (1 + count) / (REPS + 1),
        "fold_min": min(v[0] for v in values),
        "fold_max": max(v[0] for v in values),
    }, scores


def controls(g, folder, check):
    rows = []
    inventory = []
    assoc = []
    for n in [N, 7158]:
        meta, groups = arrays(g, n)
        for key, u in groups.items():
            inventory.extend(
                [{"source": n, "panel": key, "probe": k} for k in u.columns]
            )
        if n == N:
            labels = meta["bone mineral density"].eq("low BMD").astype(int)
            scopes = {
                "post": meta.state.eq("postmenopausal"),
                "pre": meta.state.eq("premenopausal"),
                "pooled": np.ones(len(meta), bool),
            }
        else:
            labels = meta.title.str.contains("low PBM", case=False).astype(int)
            scopes = {"peak": np.ones(len(meta), bool)}
        for scope, use in scopes.items():
            y = labels[use].to_numpy()
            parts = [(tr, te) for i, size, tr, te in bf.subsets(y, n) if size == "full"]
            for group, c in groups.items():
                data = c.loc[use].to_numpy()
                for name, inp in [("intensity", data), ("rank", bd.rank(data))]:
                    test, scores = diagnose(inp, y, parts)
                    primary = (
                        scope == "post"
                        and group == "hybridization"
                        and name == "intensity"
                    )
                    rows.append(
                        dict(
                            source=n,
                            stratum=scope,
                            panel=group,
                            scale=name,
                            primary=primary,
                            warning=primary
                            and test["auc"] > 0.70
                            and test["p"] <= 0.05,
                            **test,
                        )
                    )
                    if primary:
                        x, old, genes = bd.load_training(folder, N)
                        np.testing.assert_array_equal(y, old)
                        for i, ((tr, te), s) in enumerate(
                            zip(parts, scores, strict=True)
                        ):
                            results, _ = ba.outputs(n, x, y, genes, i, "full", tr, te)
                            for method in ["generated", "direct", "projected"]:
                                pred = x[te] @ ba.unit(results[method])
                                assoc.append(
                                    {
                                        "fold": i,
                                        "method": method,
                                        "agreement": spearmanr(s, pred).statistic,
                                        "control_auc": roc_auc_score(y[te], s),
                                        "human_auc": roc_auc_score(y[te], pred),
                                    }
                                )
    bd.publish("controls/probes.csv", pd.DataFrame(inventory), check)
    bd.publish("controls/diagnostic.csv", pd.DataFrame(rows), check)
    bd.publish("controls/agreement.csv", pd.DataFrame(assoc), check)
    print("Technical controls", rows[0], flush=True)


def corrected(g, folder, check):
    lock(g, folder, True)
    tracking = []
    records = []
    signals = []
    with patch.object(bf, "NET", MODELS):
        for x, c, y, genes, i, tr, te, sp in source(g, folder):
            out, rows = ba.outputs(N, c, y, genes, i, "control_adjusted", tr, te)
            tracking.extend(rows)
            signals.append(out)
            for method, v in out.items():
                records.append(
                    {
                        "fold": i,
                        "method": method,
                        "auc": roc_auc_score(y[te], c[te] @ ba.unit(v)),
                    }
                )
    v = pd.DataFrame(
        {
            "adjusted_" + k: np.mean([a[k] for a in signals], axis=0)
            for k in ["generated", "direct", "projected"]
        },
        index=genes,
    )
    axes = ba.frozen()
    other = bd.cd.read(bs.EX / "axes.csv.gz").set_index("gene")
    selected = pd.concat(
        [
            axes[["56815_full_generated", "56815_full_direct", "56815_full_projected"]],
            other[["56815_pooled_generated", "56815_pre_generated"]],
            v,
        ],
        axis=1,
    )
    tests = []
    genesigns = []
    for series in bd.TEST:
        x2, m = valid.read(g, folder, series)
        available = x2.columns
        if series == 56814:
            use = {k: m.state.eq(k + "menopausal") for k in ["post", "pre"]}
            label = m["bone mineral density"].eq("low BMD")
        else:
            use = {str(series): np.ones(len(m), bool)}
            label = m.title.str.contains(r"low (?:BMD|PBM)", case=False)
        for name, i in use.items():
            yy = label[i].astype(int).values
            xout = x2.loc[i].to_numpy()
            scores = xout @ ba.unit(selected.loc[available].to_numpy().T).T
            b = valid.interval(scores, yy, yy, True)
            for j, method in enumerate(selected.columns):
                lo, hi = np.quantile(b[j], [0.025, 0.975])
                dlo, dhi = np.quantile(b[j] - b[0], [0.025, 0.975])
                tests.append(
                    {
                        "evaluation": name,
                        "method": method,
                        "n": len(yy),
                        "auc": roc_auc_score(yy, scores[:, j]),
                        "low": lo,
                        "high": hi,
                        "delta_low": dlo,
                        "delta_high": dhi,
                    }
                )
            if series == 56814:
                target = ba.diff(xout, yy)
                for scope, original in [("post", x)] + [
                    (tag, t) for n, tag, t, _, _, _ in bs.variants(g, folder)
                ]:
                    if scope == "post":
                        y0 = y
                    else:
                        meta = bd.metadata(g, N)
                        if scope == "pre":
                            meta = meta[meta.state.eq("premenopausal")]
                        y0 = meta["bone mineral density"].eq("low BMD").to_numpy(int)
                    delta = ba.diff(original, y0)
                    ok = (target != 0) & (delta != 0)
                    genesigns.append(
                        {
                            "train": scope,
                            "test": name,
                            "nonzero": ok.sum(),
                            "same_sign": ((target * delta) > 0).sum(),
                            "cosine": ba.unit(target) @ ba.unit(delta),
                            "rank": spearmanr(delta, target).statistic,
                            "forward_auc": roc_auc_score(yy, xout @ ba.unit(delta)),
                            "reverse_auc": roc_auc_score(
                                y0, original @ ba.unit(target)
                            ),
                        }
                    )
    bd.publish("controls/held.csv", pd.DataFrame(records), check)
    bd.publish("controls/tracking.csv", pd.DataFrame(tracking), check)
    bd.publish("controls/check.csv", pd.DataFrame(tests), check)
    bd.publish("controls/agreements.csv", pd.DataFrame(genesigns), check)
    print(pd.DataFrame(records).groupby("method").auc.mean().round(3))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--seed", type=int, choices=SEEDS)
    p.add_argument("--lock", action="store_true")
    p.add_argument("--score", action="store_true")
    p.add_argument("--diagnostics", action="store_true")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--resume", action="store_true")
    g.add_argument("--check", action="store_true")
    a = p.parse_args()
    bf.eligible()
    if a.lock:
        lock(a.raw, a.folder, a.check)
    elif a.score:
        corrected(a.raw, a.folder, a.check)
    elif a.diagnostics:
        controls(a.raw, a.folder, a.check)
    else:
        for s in (a.seed,) if a.seed else SEEDS:
            train(a.raw, a.folder, s, a.check, a.resume)
