"""Learn paired bone formation contrasts using the shared release and all locked folds."""

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.model_selection import KFold

from iteration_scope import local_imports, require_local

with local_imports():
    import blood_fit as bf
    from blood_fit import HERE, SEEDS, STEPS, Space
with local_imports():
    from context_data import publish, stamp
require_local(bf, bf.label_fit)
P = HERE / "formation"
SEED = 21122026
SIZES = (8, 12, 16)
PLAN = "f4d4edf34941c00be8f36af7b257a06e776c6ad5"
RAW = "GSE200492_logCPM-normalized.txt.gz"
SHA = "2b523bf68a2ed8062122041955f448606cd83cf5e783c2d0c752b350d1d657ab"


def matrix(path, pattern, n, times):
    a = pd.read_csv(path, sep="\t", index_col=0, float_precision="round_trip")
    values = a.index.str.replace(r"\.[0-9]+$", "", regex=True)
    kept = values.str.fullmatch(r"ENSG[0-9]{11}") & ~values.duplicated(keep=False)
    a = a.loc[kept].copy()
    a.index = values[kept]
    keys = {}
    for col in a:
        donor, day = re.fullmatch(pattern, col, flags=re.IGNORECASE).groups()
        key = (donor, int(day))
        if key in keys:
            raise ValueError("Ambiguous donor-day")
        keys[key] = col
    donors = sorted({t for t, _ in keys})
    if (
        len(donors) != n
        or len(keys) != n * len(times)
        or not np.isfinite(a.to_numpy()).all()
    ):
        raise ValueError("Different roster")
    x = np.stack([a[[keys[d, k] for d in donors]].to_numpy(float).T for k in times])
    return x, np.asarray(donors), a.index.to_numpy(str)


def data(root):
    path = root / RAW
    if stamp(path) != SHA:
        raise ValueError("Unexpected public input")
    x, d, g = matrix(path, r"(.+)D([0-9]+)", 20, [0, 7, 21])
    if len({u.split("-")[0] for u in d}) != 20 or len(g) < 15000:
        raise ValueError("Repeated donor or short panel")
    return x, d, g


def jobs():
    for i, (train, test) in enumerate(
        KFold(5, shuffle=True, random_state=SEED).split(np.arange(20))
    ):
        order = np.random.default_rng([SEED, i]).permutation(train)
        flip = np.random.default_rng([SEED, i, 9]).permutation(train)[:8]
        for n in SIZES:
            yield f"f{i}-{n}", np.sort(order[:n]), test, np.array([], int)
        yield f"f{i}-null", train, test, np.sort(flip)


def space(x, genes, job):
    name, ids, test, flip = job
    if set(ids) & set(test) or not set(flip) <= set(ids):
        raise ValueError("Donor leak")
    use = np.sort(np.r_[ids, test])
    donor = np.tile(use, 2)
    y = np.repeat([0, 1], len(use))
    y[np.isin(donor, flip)] = 1 - y[np.isin(donor, flip)]
    a = np.vstack([x[0, use], x[-1, use]])
    mask = np.isin(donor, ids)
    b = a[mask]
    ix = np.argsort(-b.var(axis=0), kind="stable")[:256]
    fit = PCA(n_components=8, svd_solver="full").fit(b[:, ix])
    sd = np.sqrt(fit.explained_variance_)
    if sd.min() < 1e-8:
        raise ValueError("Degenerate training data")
    dual = fit.components_.T / sd
    z = (a[:, ix] - fit.mean_) @ dual
    s = Space(name, z.astype(np.float32), y, donor, ids, test, genes[ix], dual)
    s.validate()
    return s, a, mask


def path(name, seed):
    return P / "fits" / f"{name}-{seed}.npz"


def fit(s, seed, check=False):
    out = path(s.name, seed)
    if check or not out.exists():
        vals = bf.fit(s, seed)
        if not check:
            tmp = out.with_suffix(".tmp")
            with tmp.open("wb") as h:
                np.savez_compressed(h, **vals)
            tmp.replace(out)
    with np.load(out, allow_pickle=False) as z:
        status = bf.verify(z, s.name, seed, s.signature())
        if check:
            if set(z.files) != set(vals):
                raise ValueError("Different model components")
            for key, a in vals.items():
                np.testing.assert_array_equal(a, z[key])
    print(s.name, seed, status, flush=True)
    if status != "completed":
        raise ValueError("Keep incomplete fits for review")


def receipt():
    files = [
        HERE / v
        for v in [
            "FORMATION_PLAN.md",
            "formation_fit.py",
            "v17.py",
            "label_fit.py",
            "blood_fit.py",
            "balance.py",
            "label_lock.py",
        ]
    ]
    files.extend(
        [HERE.parent / "formulation.json", P / "folds.csv", P / "training.json"]
    )
    return {str(x.relative_to(HERE.parent)): stamp(x) for x in files}


def run(root, prepare, start, stride, check):
    if not 0 <= start < stride:
        raise ValueError("Invalid work partition")
    bf.eligible()
    x, d, g = data(root)
    plans = []
    rows = []
    fingerprints = {}
    for job in jobs():
        name, train, test, flip = job
        s, _, _ = space(x, g, job)
        fingerprints[name] = s.signature()
        for i in np.r_[train, test]:
            rows.append(
                {"model": name, "donor": d[i], "held": i in test, "flipped": i in flip}
            )
        for seed in SEEDS:
            plans.append((s, seed))
    if len(plans) != 40:
        raise ValueError("Missing seeds")
    (P / "fits").mkdir(parents=True, exist_ok=True)
    verify = check or not prepare
    publish(P / "folds.csv", pd.DataFrame(rows), verify)
    publish(
        P / "training.json",
        {
            "study": PLAN,
            "input": SHA,
            "file": RAW,
            "n": len(d),
            "genes": len(g),
            "release": bf.VERSION,
            "arm": bf.ARM,
            "seeds": list(SEEDS),
            "steps": list(STEPS),
            "folds": fingerprints,
        },
        verify,
    )
    publish(P / "manifest.json", receipt(), verify)
    if prepare:
        print(len(plans), x.shape)
        return
    for s, k in plans[start::stride]:
        fit(s, k, check)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--prepare", action="store_true")
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--stride", type=int, default=1)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
