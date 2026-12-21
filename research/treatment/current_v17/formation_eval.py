"""Hold out people and compare the committed profiles to a separate bone formation study."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_profiles as pred
    from formation_profiles import (
        HERE,
        LAST,
        TARGETS,
        P,
        f,
        publish,
        read,
        stamp,
    )
require_local(pred, f)
OTHER = "GSE185951_hMSCdonor_normalized_counts.txt.gz"
SHA = "8f8494bdefbca566ea6649737622ed677ef25943f4ef17523104ccee3ba2d499"
MAIN = f"generated_{LAST}"
REPS = 5000
FILES = ["people.csv.gz", "metrics.csv", "paired.csv", "genes.csv.gz", "agreement.csv"]


def external(folder):
    path = folder / OTHER
    if stamp(path) != SHA:
        raise ValueError("Wrong external file")
    x, d, g = f.matrix(path, r"hMSC_([0-9]+)_day([0-9]+)", 5, [0, 7, 14])
    if (x < 0).any():
        raise ValueError("Negative counts")
    return np.log2(1 + x), d, g


def similarity(a, b):
    error = float(np.linalg.norm(a - b))
    denom = float(np.linalg.norm(b))
    size = float(np.linalg.norm(a))
    if not np.isfinite([error, denom, size]).all() or denom <= 0 or size <= 0:
        raise ValueError("Zero or invalid vector")
    return float(np.dot(a, b) / (size * denom)), (error / denom) ** 2, size / denom


def people(h, g, m, gx, donors, deltas, rows, genes, study, name, day, size, ids):
    # Intersect by identifier without reordering either input first.
    kept, i, j = np.intersect1d(g, gx, assume_unique=True, return_indices=True)
    if len(kept) < 10000:
        raise ValueError("Different expression panels")
    if not (np.array_equal(kept, g[i]) and np.array_equal(kept, gx[j])):
        raise ValueError("Gene alignment")
    for method, v in h.items():
        for k in ids:
            shared = {
                "study": study,
                "day": day,
                "size": size,
                "fold": name,
                "method": method,
                "donor": donors[k],
            }
            cosine, ratio, norm = similarity(v[i], deltas[k, j])
            rows.append(
                dict(
                    **shared,
                    n_genes=len(kept),
                    cosine=cosine,
                    error_ratio=ratio,
                    length_ratio=norm,
                )
            )
            if method not in ("direct", "projected", MAIN):
                continue
            for gene, target in m.items():
                a = np.flatnonzero(g == target)
                b = np.flatnonzero(gx == target)
                x = float(v[a.item()]) if len(a) else None
                y = float(deltas[k, b.item()]) if len(b) else None
                match = None if x is None or y is None else int(x * y > 0)
                genes.append(
                    dict(
                        **shared,
                        gene=gene,
                        target=target,
                        predicted=x,
                        observed=y,
                        agree=match,
                    )
                )


def gather(root):
    h, g = pred.frozen()
    x, d, g0 = f.data(root)
    a, other, gx = external(root)
    if not np.array_equal(g, g0):
        raise ValueError("Changed expression map")
    m = read(P / "panel.csv").query("gene != ''").set_index("gene").target.to_dict()
    if set(m) != set(TARGETS):
        raise ValueError("Treatment panel changed")
    rows = []
    genes = []
    for name, train, test, flip in f.jobs():
        size = "null" if len(flip) else str(len(train))
        for t, day in enumerate((7, 21), 1):
            people(
                h[name],
                g,
                m,
                g,
                d,
                x[t] - x[0],
                rows,
                genes,
                "held",
                name,
                day,
                size,
                test,
            )
    for size in ["8", "12", "16", "null"]:
        avg = {
            k: np.mean([h[f"f{i}-{size}"][k] for i in range(5)], axis=0)
            for k in h["f0-16"]
        }
        if size == "16":
            for k, v in pred.average(h).items():
                np.testing.assert_array_equal(avg[MAIN if k == "generated" else k], v)
        for t, day in enumerate((7, 14), 1):
            people(
                avg,
                g,
                m,
                gx,
                other,
                a[t] - a[0],
                rows,
                genes,
                "external",
                "mean",
                day,
                size,
                np.arange(len(other)),
            )
    return pd.DataFrame(rows), pd.DataFrame(genes), len(gx)


def draw(n):
    return np.random.default_rng(f.SEED).integers(0, n, size=(REPS, n))


def interval(x, idx):
    return np.quantile(x[idx].mean(axis=1), [0.025, 0.975])


def summarize(t):
    overall = []
    paired = []
    keys = ["study", "day", "size"]
    for (study, day, size), tab in t.groupby(keys, sort=False):
        n = 20 if study == "held" else 5
        data = tab.pivot(index="donor", columns="method", values="cosine").sort_index()
        if len(data) != n or data.isna().any().any():
            raise ValueError("Missing donor")
        ix = draw(n)
        scope = {"study": study, "day": day, "size": size, "n": n}
        for method, q in tab.groupby("method", sort=False):
            x = data[method].to_numpy()
            l, u = interval(x, ix)
            overall.append(
                dict(
                    **scope,
                    method=method,
                    n_genes=q.n_genes.unique().item(),
                    cosine=x.mean(),
                    low=l,
                    high=u,
                    positive=int((x > 0).sum()),
                    error_ratio=q.error_ratio.mean(),
                    beats_zero=int((q.error_ratio < 1).sum()),
                    length_ratio=q.length_ratio.mean(),
                )
            )
        for metric, weight in [("cosine", 1), ("error_ratio", -1)]:
            values = tab.pivot(
                index="donor", columns="method", values=metric
            ).sort_index()
            for method in [x for x in values if x.startswith("generated")]:
                for baseline in ("direct", "projected"):
                    diff = (
                        values[method].to_numpy() - values[baseline].to_numpy()
                    ) * weight
                    low, high = interval(diff, ix)
                    paired.append(
                        dict(
                            **scope,
                            metric=metric,
                            method=method,
                            control=baseline,
                            gain=diff.mean(),
                            low=low,
                            high=high,
                            wins=int((diff > 0).sum()),
                            ties=int((diff == 0).sum()),
                            losses=int((diff < 0).sum()),
                        )
                    )
    return pd.DataFrame(overall), pd.DataFrame(paired)


def signs(t):
    vals = []
    keys = ["study", "day", "size", "method", "gene"]
    for key, tab in t.groupby(keys, sort=False):
        if not tab.donor.is_unique:
            raise ValueError("Repeated donor")
        x, y = tab.predicted, tab.observed
        n = int(tab.agree.count())
        vals.append(
            dict(
                **dict(zip(keys, key, strict=True)),
                available=n,
                matches=int(tab.agree.sum()) if n else None,
                forecast=x.mean(),
                actual=y.mean(),
                predicted_up=int((x > 0).sum()) if x.count() else None,
                observed_up=int((y > 0).sum()) if y.count() else None,
                observed_down=int((y < 0).sum()) if y.count() else None,
            )
        )
    return pd.DataFrame(vals)


def verdict(overall, paired, sign):
    p = paired[
        (paired.method == MAIN)
        & (paired["size"] == "16")
        & (paired.day != 7)
        & paired.metric.eq("cosine")
    ]
    h = p[p.study == "held"]
    e = p[p.study == "external"]
    row = overall[
        (overall.study == "external")
        & (overall.day == 14)
        & (overall["size"] == "16")
        & (overall.method == MAIN)
    ]
    if len(h) != 2 or len(e) != 2 or len(row) != 1:
        raise ValueError("Missing control")
    gain = bool((h.low > 0).all() and (e.gain > 0).all() and row.positive.item() == 5)
    out = {}
    for gene in TARGETS:
        q = sign[
            (sign.method == MAIN)
            & (sign["size"] == "16")
            & sign.gene.eq(gene)
            & (sign.day != 7)
        ]
        u = q[q.study.eq("held")].iloc[0]
        v = q[q.study.eq("external")].iloc[0]
        out[gene] = bool(
            (u.available, v.available) == (20, 5) and u.matches >= 16 and v.matches == 5
        )
    return {"prefer_generated": gain, "repeatable_direction": out}


def run(root, check):
    t, z, ext = gather(root)
    overall, paired = summarize(t)
    sign = signs(z)
    decision = verdict(overall, paired, sign)
    for name, value in zip(FILES, (t, overall, paired, z, sign), strict=True):
        publish(P / name, value, check)
    files = {
        str(a.relative_to(HERE)): stamp(a)
        for a in [HERE / "formation_eval.py", P / "lock.json", *[P / n for n in FILES]]
    }
    publish(
        P / "decision.json",
        dict(**decision, archive=files, external=OTHER, genes=ext, source_sha256=SHA),
        check,
    )
    print(decision)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
