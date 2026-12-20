"""Keep whole scan days together and measure technical label separation."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold

import blood_controls as bc
import blood_data as bd
import blood_fit as bf
import blood_headers as bh
import blood_subsets as bs
import blood_validate as valid
from v17 import HERE, SEEDS

PLAN = "7572e68e9c48350478b978a6a732845a05d1a315"
FIRST, SECOND = bh.SOURCE
ROOT = bd.B / "timing"
NET = ROOT / "models"
REPS = 9999
SEED = bd.SEED
TESTS = ("generated", "direct", "projected")
SCOPES = ("post", "pre", "pooled")
ADJUST = "preparation"


def matrices(g, folder, n):
    meta = bd.metadata(g, n)
    if n == FIRST:
        genes = bd.cd.read(bd.B / "genes.csv.gz").gene.to_numpy(str)
        m = next(t for t in bs.variants(g, folder) if t[1] == "pooled")
        x = m[2]
    else:
        x, obs = valid.read(g, folder, n)
        if not obs.equals(meta):
            raise ValueError("Wrong outside series")
        genes = x.columns.to_numpy(str)
        x = x.to_numpy()
    frame, digest = bh.dates(g, folder, n)
    if (
        not frame.scan.notna().all()
        or not frame.index.equals(meta.index)
        or len(x) != len(meta)
    ):
        raise ValueError("Incomplete timing")
    frame["day"] = frame.scan.dt.normalize()
    frame["month"] = frame.scan.dt.to_period("M")
    frame["year"] = frame.scan.dt.year
    y = meta["bone mineral density"].eq("low BMD").to_numpy(int)
    for scope in SCOPES:
        use = (
            meta.state.eq(scope + "menopausal").to_numpy()
            if scope != "pooled"
            else np.ones(len(meta), bool)
        )
        yield n, scope, x[use], y[use], genes, frame[use].copy(), digest


def splits(y, n):
    return [(a, b) for _, size, a, b in bf.subsets(y, n) if size == "full"]


def table(y, days):
    days = np.asarray(days)
    _, groups = np.unique(days, return_inverse=True)
    n = np.bincount(groups)
    pos = np.bincount(groups, weights=y).astype(int)
    neg = n - pos
    return groups, n, neg, pos


def timing(y, days):
    groups, n, neg, pos = table(y, days)
    mixed = (pos > 0) & (neg > 0)
    total = int(y.sum() * (len(y) - y.sum()))
    same = int(neg @ pos)
    loo = (y.sum() - y) / (len(y) - 1)
    others = n[groups] - 1
    probability = np.divide(pos[groups] - y, others, out=loo.copy(), where=others > 0)
    observed = np.sum((pos / n - y.mean()) ** 2 * n) / np.sum((y - y.mean()) ** 2)
    return {
        "total": len(y),
        "high": (1 - y).sum(),
        "low": y.sum(),
        "blocks": len(n),
        "mixed": mixed.sum(),
        "only_high": (pos == 0).sum(),
        "only_low": (neg == 0).sum(),
        "single": (n == 1).sum(),
        "usable": int(n[mixed].sum()),
        "pairs": total,
        "within": same,
        "between": total - same,
        "variance": observed,
        "loo_auc": roc_auc_score(y, probability),
    }


def shuffle(y, days):
    groups, n, _neg, _pos = table(y, days)
    design = np.eye(len(n))[groups]
    labels = np.tile(y, (1 + REPS, 1))
    labels[1:] = np.random.default_rng(SEED).permuted(labels[1:], axis=1)
    observed = labels @ design
    ratio = np.sum((observed / n - y.mean()) ** 2 * n, axis=1) / np.sum(
        (y - y.mean()) ** 2
    )
    p = (1 + np.sum(ratio[1:] >= ratio[0] - 1.0e-12)) / (1 + REPS)
    return ratio[0], p


def timing_score(y, z, tr, te):
    frame = pd.DataFrame({"y": y[tr], "day": z.day.iloc[tr].to_numpy()})
    values = (
        z.day.iloc[te].map(frame.groupby("day").y.mean()).fillna(y[tr].mean()).values
    )
    return roc_auc_score(y[te], values)


def mixed_folds(n, scope, x, y, genes, frame):
    days = frame.day.to_numpy()
    if timing(y, days)["mixed"] < 3:
        return
    k = StratifiedGroupKFold(n_splits=3, shuffle=True, random_state=SEED)
    parts = list(k.split(x, y, groups=days))
    if any(
        np.bincount(y[tr], minlength=2).min() < 5 or len(np.unique(y[te])) < 2
        for tr, te in parts
    ):
        return
    for i, (tr, te) in enumerate(parts):
        if set(days[tr]) & set(days[te]):
            raise ValueError("Date leakage")
        yield i, tr, te


def jobs(g, folder):
    for n in bh.SOURCE:
        for _, scope, x, y, genes, frame, _ in matrices(g, folder, n):
            for i, tr, te in mixed_folds(n, scope, x, y, genes, frame):
                yield n, scope, x, y, genes, frame, i, tr, te
            if n == FIRST and scope == "post":
                _meta, panel = bc.arrays(g, n)
                controls = panel["other"].loc[frame.index].to_numpy()
                if controls.shape != (40, 24):
                    raise ValueError("Unexpected preparation control count")
                np.testing.assert_array_equal(x, bd.load_training(folder, n)[0])
                for i, (tr, te) in enumerate(splits(y, n)):
                    yield (
                        n,
                        ADJUST,
                        bc.adjust(x, controls, tr),
                        y,
                        genes,
                        frame,
                        i,
                        tr,
                        te,
                    )


def train(g, folder, seed, check, resume):
    bf.eligible()
    NET.mkdir(parents=True, exist_ok=True)
    for n, name, x, y, genes, frame, i, tr, te in jobs(g, folder):
        sp = bf.space(x, y, genes, tr, te, bf.fold(n, i, name))
        path = NET / bf.path(sp.name, seed).name
        if resume and path.exists():
            with np.load(path, allow_pickle=False) as old:
                bf.verify(old, sp.name, seed, sp.signature())
            continue
        state = bf.fit(sp, seed)
        status = bf.verify(state, sp.name, seed, sp.signature())
        if check:
            with np.load(path, allow_pickle=False) as old:
                if set(state) != set(old.files) or any(
                    v.dtype != old[k].dtype
                    or v.shape != old[k].shape
                    or v.tobytes() != old[k].tobytes()
                    for k, v in state.items()
                ):
                    raise ValueError("Fit changed")
        else:
            tmp = path.with_suffix(".tmp")
            with tmp.open("wb") as h:
                np.savez_compressed(h, **state)
            tmp.replace(path)
        print(sp.name, seed, status, flush=True)


def lock(g, folder, check):
    bf.eligible()
    hashes = {}
    headers = {n: bh.dates(g, folder, n)[1] for n in bh.SOURCE}
    for n, tag, x, y, genes, frame, i, tr, te in jobs(g, folder):
        sp = bf.space(x, y, genes, tr, te, bf.fold(n, i, tag))
        for seed in SEEDS:
            path = NET / bf.path(sp.name, seed).name
            with np.load(path, allow_pickle=False) as old:
                status = bf.verify(old, sp.name, seed, sp.signature())
            hashes[path.name] = {
                "sha256": bd.cd.stamp(path),
                "training": sp.signature(),
                "status": status,
                "n": len(tr),
                "held": len(te),
            }
    if set(hashes) != {k.name for k in NET.glob("*.npz")}:
        raise ValueError("Extra fits")
    code = [
        "BLOOD_DATES.md",
        "blood_dates.py",
        "blood_headers.py",
        "blood_controls.py",
        "blood/models.json",
        "blood/subsets/lock.json",
    ]
    bd.publish(
        "timing/lock.json",
        {
            "plan": PLAN,
            "models": hashes,
            "header_sha256": headers,
            "sha256": {k: bd.cd.stamp(HERE / k) for k in code},
        },
        check,
    )
    print(len(hashes), "date fits")


def info(g, folder, check):
    rows = []
    train = []
    for n in bh.SOURCE:
        for _, scope, x, y, genes, frame, digest in matrices(g, folder, n):
            for variable in ("day", "month", "year", "scanner"):
                use = frame[variable].notna()
                if not use.any():
                    continue
                obs = frame.loc[use, variable].to_numpy()
                base = timing(y[use], obs)
                if variable == "day":
                    val, p = shuffle(y, obs)
                    np.testing.assert_allclose(base["variance"], val)
                    base["day_p"] = p
                    base["later_auc"] = roc_auc_score(
                        y, frame.scan.astype("int64").values
                    )
                    base["grouped_folds"] = len(
                        list(mixed_folds(n, scope, x, y, genes, frame))
                    )
                rows.append(
                    dict(
                        series=n,
                        scope=scope,
                        block=variable,
                        missing=(~use).sum(),
                        **base,
                    )
                )
            for i, (tr, te) in enumerate(splits(y, n)):
                train.append(
                    {
                        "series": n,
                        "scope": scope,
                        "fold": i,
                        "held": len(te),
                        "date_in_train": int(
                            frame.day.iloc[te].isin(frame.day.iloc[tr]).sum()
                        ),
                        "auc": timing_score(y, frame, tr, te),
                    }
                )
    bd.publish("timing/layout.csv", pd.DataFrame(rows), check)
    bd.publish("timing/timing_only.csv", pd.DataFrame(train), check)
    print(
        pd.DataFrame(rows)
        .query("block=='day'")[
            ["series", "scope", "blocks", "mixed", "within", "day_p", "grouped_folds"]
        ]
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--seed", type=int, choices=SEEDS)
    p.add_argument("--lock", action="store_true")
    p.add_argument("--info", action="store_true")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--resume", action="store_true")
    g.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.lock:
        lock(a.raw, a.folder, a.check)
    elif a.info:
        info(a.raw, a.folder, a.check)
    else:
        for s in (a.seed,) if a.seed else SEEDS:
            train(a.raw, a.folder, s, a.check, a.resume)
