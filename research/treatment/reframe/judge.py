"""Compare registered scores at equal budgets. Preserve shared missing answers in bounds."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from common import HERE, MODEL, ROOT, K, read, save
from shortlist import META, SIZES, verify

PG = [MODEL, MODEL + " repeat"]


def metrics(q, scores):
    keep = q.hit.notna()
    b = q.loc[keep]
    y = b.hit.to_numpy()
    arr = b[scores].to_numpy()
    r = rankdata(arr, axis=0)
    r = r - r.mean(axis=0)
    a = rankdata(b.direct.to_numpy())
    a -= a.mean()
    denom = np.linalg.norm(a) * np.linalg.norm(r, axis=0)
    rho = np.divide(a @ r, denom, out=np.full(len(scores), np.nan), where=denom > 0)
    values = []
    for name in scores:
        g = b.groupby(name, sort=True).hit.agg(["sum", "size"]).iloc[::-1]
        h = g.cumsum()
        values.append(
            float((g["sum"] * h["sum"] / h["size"]).sum() / y.sum())
            if y.sum()
            else np.nan
        )
    return pd.DataFrame(
        {
            "method": scores,
            "scored": len(y),
            "eligible": len(q),
            "known_hits": int(y.sum()),
            "families": b.family.nunique(),
            "rho": rho,
            "average_precision": values,
        }
    )


def compare_methods(panel, cols, choices, scope, seed):
    p = panel.reset_index(drop=True)
    if not p.key.is_unique or not p.key.is_monotonic_increasing:
        raise ValueError("Bad tie order")
    starts = metrics(p, cols)
    index = pd.Index(p.key)
    selected = np.zeros((len(p), len(cols)), dtype=int)
    lookup = choices.set_index(["scope", "method"]).sort_index()
    for j, n in enumerate(cols):
        docs = lookup.loc[(scope, n)].sort_values("rank")
        high = np.argsort(-p[n].values, kind="stable")[:K]
        if not np.array_equal(docs.key.values, index[high]) or not np.allclose(
            docs.score, p[n].values[high], atol=1e-14, rtol=1e-14
        ):
            raise ValueError("Frozen list changed")
        selected[high, j] = 1
    yes = p.hit.eq(1).astype(int).to_numpy()
    lost = p.hit.isna().astype(int).to_numpy()
    starts["scope"] = scope
    starts["matches"] = yes @ selected
    starts["unknown"] = lost @ selected
    starts["misses"] = K - starts.matches - starts.unknown
    starts["most"] = starts.matches + starts.unknown
    starts["growth_warnings"] = (p.hit.eq(1) & p.growth.eq("warning")).to_numpy(
        int
    ) @ selected
    starts["within"] = (p.hit.eq(1) & p.free_peak_min_uM.ge(10)).to_numpy(
        int
    ) @ selected
    starts["previous_open"] = (p.hit.eq(1) & p.result.eq("Too little data")).to_numpy(
        int
    ) @ selected
    starts["both_patterns"] = (p.hit.eq(1) & p.other_bone.eq(1)).to_numpy(
        int
    ) @ selected
    starts["qualified_pairs"] = p.pair_min.eq(1).to_numpy(int) @ selected
    unique, idx = np.unique(p.family, return_inverse=True)
    rng = np.random.default_rng(seed)
    counts = rng.multinomial(len(unique), np.ones(len(unique)) / len(unique), size=5000)
    result = []
    for name in PG:
        pg = ("Original / " if scope == "earlier" else "") + name
        if pg not in cols:
            raise ValueError("Missing comparison")
        j = cols.index(pg)
        diff = selected[:, j, None] - selected
        fixed = yes @ diff
        lo = fixed + lost @ np.minimum(diff, 0)
        hi = fixed + lost @ np.maximum(diff, 0)
        s = np.zeros((len(unique), len(cols)))
        np.add.at(s, idx, yes[:, None] * diff)
        boot = counts @ s
        a, b = np.quantile(boot, [0.025, 0.975], axis=0)
        result.append(
            pd.DataFrame(
                {
                    "scope": scope,
                    "leader": pg,
                    "method": cols,
                    "overlap": selected[:, j] @ selected,
                    "observed": fixed,
                    "least": lo,
                    "most": hi,
                    "bootstrap_low": a,
                    "bootstrap_high": b,
                }
            )
        )
    return starts, pd.concat(result, ignore_index=True)


def outputs():
    verify()
    v = read(HERE / "medicines.csv")
    features = [
        "key",
        "family",
        "direct",
        "hit",
        "pair_min",
        "growth",
        "free_peak_min_uM",
        "other_bone",
        "result",
    ]
    d = v[features]
    s = read(HERE / "scores.csv.gz")
    cols = list(s.columns[len(META) :])
    z = s.merge(d, on=["key", "family"], validate="1:1", how="left")
    older = (
        read(ROOT / "repurpose/rankings.csv").query("role=='listed'").sort_values("key")
    )
    original = (
        read(ROOT / "repurpose/assays.csv").query("role=='listed'").set_index("key")
    )
    h = older.iloc[:, 4:].copy()
    h["Earlier observation"] = older.key.map(original.target)
    h = h.add_prefix("Original / ")
    earlier = list(h)
    h["key"] = older.key
    existing = h.merge(d, on="key", validate="1:1")
    p = read(HERE / "picks.csv")
    history = read(HERE / "history.csv")
    choices = pd.concat(
        [u[["scope", "method", "rank", "score", "key"]] for u in [p, history]],
        ignore_index=True,
    )
    compare = []
    changes = []
    for idx, (scope, panel, methods) in enumerate(
        [
            ("added", z[z.group.eq("added")], cols),
            (
                "original",
                z[z.group.eq("original")].merge(h, on="key", validate="1:1"),
                cols + earlier,
            ),
            ("all", z, cols),
            ("earlier", existing, earlier),
        ]
    ):
        x, q = compare_methods(panel, methods, choices, scope, 1201 + idx)
        compare.append(x)
        changes.append(q)
    choices = choices.merge(
        v[
            [
                "key",
                "name",
                "group",
                "coverage",
                "hit",
                "direct",
                "growth",
                "blood",
                "pair_min",
            ]
        ],
        on="key",
        validate="m:1",
        how="left",
    )
    return (
        pd.concat(compare, ignore_index=True),
        pd.concat(changes, ignore_index=True),
        choices,
    )


def curves():
    q = read(HERE / "curves.csv.gz")
    d = read(HERE / "medicines.csv")[["key", "direct", "hit"]]
    cols = list(q.columns[len(META) : -1])
    if q.columns[-1] != "size" or set(q["size"]) != set(SIZES):
        raise ValueError("Curve inputs")
    rows = []
    for size, panel in q.groupby("size"):
        t = panel.merge(d, on="key", how="left", validate="1:1")
        for name, a in [
            ("all", t),
            ("added", t[t.group.eq("added")]),
            ("original", t[t.group.eq("original")]),
        ]:
            out = metrics(a, cols)
            picks = np.argsort(-a[cols].to_numpy(), axis=0, kind="stable")[:K]
            selected = a.hit.to_numpy()[picks]
            out["unknown"] = np.isnan(selected).sum(axis=0)
            out["matches"] = (selected == 1).sum(axis=0)
            rows.append(out.assign(scope=name, size=size))
    return pd.concat(rows, ignore_index=True)


def main(check):
    t, q, p = outputs()
    save("methods.csv", t, check)
    save("differences.csv", q, check)
    save("results_per_pick.csv", p, check)
    save("learning.csv", curves(), check)
    print(
        t[
            t.method.isin(
                PG + ["Three neighbors", "Combined measured", "CellGemma measured"]
            )
        ][["scope", "method", "matches", "unknown", "within"]].to_string(index=False)
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--check", action="store_true")
    main(cli.parse_args().check)
