"""Read the osteoblast column after both rankings are locked. Resample entire families."""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

import osteoblast_fit as b
import osteoblast_lookups as look
import transfer_fit as tt
from osteoblast_fit import ROOT, ROUND, m, s

DRAWS = 10000
SEED = m.SEED
PRIMARY = b.title("all", m.MAIN)
REF = b.title("reference", m.MAIN)
REVERSED = b.title("reference", "Negative average")
REVERSE_ALL = b.title("all", "Negative average")
N = 20


def measured(folder):
    # Both the original transfer and the follow-up cross-tissue test must be sealed.
    b.frozen()
    tt.frozen()
    tables = []
    for k in (0, 1):
        sheet = look.sheet(folder, k)
        positions = look.extract(sheet)
        vals = np.asarray(
            [
                sheet[r - 1][c - 1]
                for r, c in positions[["row", "column"]].itertuples(
                    index=False, name=None
                )
            ]
        )
        if (
            vals.dtype.kind not in "if"
            or not np.isfinite(vals).all()
            or np.max(abs(vals)) <= 1
        ):
            raise ValueError("Expected inhibition in percentage points")
        tables.append(positions.assign(inhibition=vals))
    z = tables[0].merge(
        tables[1][["plate", "well", "query", "inhibition"]],
        on=["plate", "well", "query"],
        validate="1:1",
        suffixes=("", "_copy"),
    )
    if len(z) != 2214:
        raise ValueError("Changed well identities")
    np.testing.assert_allclose(z.inhibition, z.inhibition_copy, rtol=0, atol=1e-10)
    mat = s.table(ROOT / "mapping.csv")
    pd.testing.assert_frame_equal(
        z[["plate", "well", "row", "column", "source", "query"]], mat.iloc[:, :6]
    )
    wells = mat[["plate", "well", "query", "row", "column", "key", "reason"]].copy()
    wells["inhibition"] = z.inhibition
    wells["copy_delta"] = z.inhibition - z.inhibition_copy
    wells["flag"] = wells.inhibition.gt(30)
    wells["strict_flag"] = wells.inhibition.gt(50)
    return wells


def target(wells):
    z = wells[wells.key.notna()]
    if not z.reason.eq("include").all() or z.duplicated(["plate", "well"]).any():
        raise ValueError("Unmatched well")
    obs = z.groupby("key").agg(
        n=("inhibition", "size"),
        maximum=("inhibition", "max"),
        minimum=("inhibition", "min"),
        average=("inhibition", "mean"),
        by_plate=("plate", lambda x: "|".join(sorted(set(x)))),
    )
    u = s.table(ROOT / "parents.csv").join(obs, on="key", validate="1:1")
    if (
        not u.positions.equals(u.n)
        or not np.isfinite(u[["minimum", "maximum"]]).all().all()
    ):
        raise ValueError("Missing parent reading")
    u["warn"] = u.maximum.gt(30)
    u["severe"] = u.maximum.gt(50)
    u["all_warn"] = u.minimum.gt(30)
    u["disagree"] = u.warn.ne(u.all_warn)
    return u


def paired_vectors(a):
    """Compute pair contributions by family while retaining all drug-level ties."""
    y = np.asarray(a.warn, bool)
    code, families = pd.factorize(a.family, sort=True)
    k = len(families)
    pos = np.flatnonzero(y)
    neg = np.flatnonzero(~y)
    groups = a.fold.to_numpy() if "fold" in a else np.zeros(len(y), int)
    ii, jj = np.where(
        (code[pos, None] != code[neg]) & (groups[pos, None] == groups[neg])
    )
    left, right = pos[ii], neg[jj]
    pair, back, n = np.unique(
        code[left] * k + code[right], return_inverse=True, return_counts=True
    )
    return code, left, right, pair, back, n


def credit(x, i, j):
    a = x[i]
    b = x[j]
    return (a > b) + 0.5 * (a == b)


def simulation(a, x, draws=DRAWS):
    code, i, j, pair, back, n = paired_vectors(a)
    if not len(i) or not np.isfinite(x).all() or x.shape[0] != len(a):
        raise ValueError("Missing comparison")
    groups = a.fold.to_numpy() if "fold" in a else np.zeros(len(a), int)
    k = code.max() + 1
    freq = np.zeros((draws, k), dtype=np.int32)
    rng = np.random.default_rng(SEED)
    for g in sorted(set(groups)):
        levels = np.unique(code[groups == g])
        if freq[:, levels].any():
            raise ValueError("Family in two groups")
        freq[:, levels] = rng.multinomial(
            len(levels), np.full(len(levels), 1 / len(levels)), size=draws
        )
    r, c = np.divmod(pair, k)
    counts = np.column_stack(
        [np.bincount(back, weights=credit(y, i, j), minlength=len(n)) for y in x.T]
    )
    out = []
    for start in range(0, draws, 96):
        block = freq[start : start + 96]
        weights = (block[:, r] * block[:, c]).astype(float)
        denom = weights @ n
        keep = denom > 0
        out.append(weights[keep] @ counts / denom[keep, None])
    return counts.sum(0) / len(i), np.vstack(out), len(i)


def limit(a):
    return np.quantile(a, [0.025, 0.975], axis=0)


def split(t):
    if "fold" not in t:
        return np.zeros(len(t), int)
    return t.fold.to_numpy()


def ordered(a, names, scores, n=N):
    groups = split(a)
    flags = a.warn.to_numpy(int)
    selected = np.zeros(scores.shape, dtype=bool)
    if (
        not a.key.is_monotonic_increasing
        or not a.key.is_unique
        or not np.isfinite(scores).all()
    ):
        raise ValueError("Invalid input")
    k = n // len(set(groups))
    if k * len(set(groups)) != n or not k:
        raise ValueError("Unbalanced budget")
    mass = np.array([1.0])
    for group in sorted(set(groups)):
        idx = np.flatnonzero(groups == group)
        if len(idx) < k:
            raise ValueError("Group too small")
        order = np.argsort(-scores[idx], axis=0, kind="stable")[:k]
        selected[idx[order], np.arange(len(names))] = True
        mass = np.convolve(
            mass, hypergeom.pmf(np.arange(k + 1), len(idx), int(flags[idx].sum()), k)
        )
    if not np.all(selected.sum(0) == n) or not np.isclose(mass.sum(), 1):
        raise ValueError("Budget")
    return selected, mass


def overview(t, z, names, f, primary, decisions, draws=DRAWS):
    q = z[z.fraction.eq(f)].reset_index(drop=True)
    if list(q.key) != list(t.key) or not np.array_equal(split(q), split(t)):
        raise ValueError("Prediction alignment")
    X = q[names].to_numpy(float)
    y = t.warn.to_numpy(int)
    selected, mass = ordered(t, names, X)
    found = y @ selected
    unique = [len(set(t.family[v & (y == 1)])) for v in selected.T]
    chance = np.arange(len(mass)) @ mass
    k = names.index(primary)
    row = {
        "fraction": f,
        "rule": names,
        "found": found,
        "choices": N,
        "expected": chance,
        "lift": found / chance,
        "tail": [mass[h:].sum() for h in found],
        "warning_families": unique,
        "common": selected[:, k].astype(int) @ selected,
        "extra": found[k] - found,
    }
    if f == 1:
        acc, bts, num = simulation(t, X, draws)
        lo, hi = limit(bts)
        delta = bts[:, [k]] - bts
        l, h = limit(delta)
        row.update(
            correct=acc,
            low=lo,
            high=hi,
            gain=acc[k] - acc,
            gain_low=l,
            gain_high=h,
            pairs=num,
            draws=len(bts),
        )
    else:
        _, i, j, *_ = paired_vectors(t)
        row.update(
            correct=np.array([credit(x, i, j).mean() for x in X.T]), pairs=len(i)
        )
    out = pd.DataFrame(row)
    locked = decisions[decisions.fraction.eq(f)].groupby("rule").key.agg(set)
    for name, v in zip(names, selected.T, strict=True):
        if set(t.key[v]) != locked[name]:
            raise ValueError("Published choice changed")
    return out


def panel(a, x, names, label, flag="warn"):
    q = a.copy()
    q["warn"] = q[flag].astype(bool)
    q = q.sort_values("key")
    if not q.key.is_unique:
        raise ValueError("Repeated parent")
    z = x.loc[q.key, names].to_numpy(float)
    _, i, j, *_ = paired_vectors(q)
    if len(i):
        acc = [credit(col, i, j).mean() for col in z.T]
    else:
        acc = [np.nan] * len(names)
    y = q.warn.to_numpy(int)
    # A secondary subset may have fewer drugs than the original budget, so
    # intersect with the frozen choices and report its denominator separately.
    return pd.DataFrame(
        {
            "panel": label,
            "rule": names,
            "compounds": len(q),
            "families": q.family.nunique(),
            "warnings": int(y.sum()),
            "warning_families": q.family[q.warn].nunique(),
            "pairs": len(i),
            "correct": acc,
        }
    )


def sensitivities(t, scores, picks, names, wells, more=None):
    idx = scores[scores.fraction.eq(1)].set_index("key", verify_integrity=True)
    top = picks[picks.fraction.eq(1)].groupby("rule").key.agg(set)
    rows = []
    largest = t.family.value_counts().sort_index().idxmax()

    def add(k, a, flag="warn"):
        q = panel(a, idx, names, k, flag)
        selected = [a.key.isin(top[name]) for name in names]
        q["listed_slots"] = [u.sum() for u in selected]
        q["listed_warnings"] = [a.loc[u, flag].sum() for u in selected]
        rows.append(q)

    add("full", t)
    add("minimum", t, "all_warn")
    add("over 50", t, "severe")
    add("one well only", t[t.n.eq(1)])
    add("unchanged queries", t[t.unchanged])
    add("no parent transformation", t[~t.modified])
    add("exact RNA level", t[t.exact])
    add("RNA within twofold", t[t.rna])
    add("no RNA within twofold", t[~t.rna])
    add("without largest", t[t.family.ne(largest)])
    add("prior listing", t[t.listed])
    if more:
        for k, mask in more.items():
            add(k, t[mask])
    v = wells[wells.key.isin(t.key)]
    for plate, w in v.groupby("plate"):
        per = w.groupby("key").inhibition.max()
        a = t[t.key.isin(per.index)].copy()
        a["warn"] = a.key.map(per).gt(30)
        add(plate, a)
        # Remove all compounds touched by that plate, including repeated identities.
        add("omit " + plate, t[~t.key.isin(per.index)])
    res = pd.concat(rows, ignore_index=True)
    return res


def merge(v, t):
    a = v.merge(
        t[
            [
                "key",
                "maximum",
                "minimum",
                "average",
                "n",
                "by_plate",
                "warn",
                "severe",
                "all_warn",
                "disagree",
            ]
        ],
        on="key",
        validate="1:1",
    )
    if not np.array_equal(a.key, v.key) or not a.key.is_monotonic_increasing:
        raise ValueError("Incomplete evaluation")
    return a


def coverage(t):
    checks = {
        "all": np.ones(len(t), bool),
        "image": t.image,
        "RNA": t.rna,
        "exact": t.exact,
        "counts": t["count"],
        "image or counts beyond RNA": ~t.rna & (t["count"] | t.image),
        "no matching measurement": ~t[["count", "image", "rna"]].any(axis=1),
        "all three": t[["count", "image", "rna"]].all(axis=1),
    }
    return pd.DataFrame(
        [
            {
                "test": k,
                "compounds": len(t[v]),
                "families": t.family[v].nunique(),
                "warnings": t.warn[v].sum(),
                "severe": t.severe[v].sum(),
                "repeats": t.n[v].gt(1).sum(),
                "disagree": t.disagree[v].sum(),
            }
            for k, v in checks.items()
        ]
    )


def requirement(t, v):
    return bool(
        len(t) >= 100
        and t.warn.sum() >= 20
        and t.family[t.warn].nunique() >= 10
        and v.correct >= 0.6
        and v.low > 0.5
        and v.found >= 3
        and v.found >= 2 * v.expected
        and v.warning_families >= 3
    )


def judge(t, summary):
    r = summary[summary.fraction.eq(1)].set_index("rule", verify_integrity=True)
    passes = {k: requirement(t, v) for k, v in r.iterrows()}

    def advantage(arm, rule):
        key = b.title(arm, rule)
        row = r.loc[key]
        both = all(
            r.at[b.title("all", seed), "correct"]
            > r.at[b.title(arm, seed) if rule == m.MAIN else key, "correct"]
            for seed in m.SEPARATE
        )
        return bool(passes[PRIMARY] and row.gain_low > 0 and row.extra >= 2 and both)

    compare = {b.title(arm, m.MAIN): advantage(arm, m.MAIN) for arm in list(b.ARMS)[1:]}
    controls = [k for k in b.r.RULES if k not in [m.MAIN, *m.SEPARATE]]
    compare.update({b.title("all", k): advantage("all", k) for k in controls})
    compare[REVERSED] = advantage("reference", "Negative average")
    return {
        "eligible": len(t),
        "families": t.family.nunique(),
        "warnings": int(t.warn.sum()),
        "warning_families": t.family[t.warn].nunique(),
        "primary": PRIMARY,
        "minimum": passes,
        "improved": compare,
        "advance": all(compare.values()),
    }


def overlap(training, outcomes):
    same = outcomes[outcomes.status.eq("identical")].copy()
    obs = s.table(s.WIDE / "outcomes.csv").set_index("key", verify_integrity=True)
    a = same[["name", "key", "maximum", "minimum", "n", "warn"]].copy()
    a["mts0"] = a.key.map(obs.mts0)
    a["mts14"] = a.key.map(obs.mts14)
    a["source_warn"] = a.key.map(obs.flag)
    if not a.key.isin(training.key).all() or a.isna().any().any():
        raise ValueError("Missing source overlap")
    return a


def publish(t, top, summary, files, folder, round_path, check):
    details = top.merge(
        t[
            [
                "key",
                "family",
                "maximum",
                "minimum",
                "n",
                "warn",
                "severe",
                "all_warn",
                "listed",
            ]
        ],
        on="key",
        validate="m:1",
    )
    z = summary.set_index(["fraction", "rule"])
    actual = details.groupby(["fraction", "rule"]).warn.sum().reindex(z.index)
    np.testing.assert_array_equal(actual, z.found)
    labels = t.name + " (" + t.key + ")"
    report = pd.DataFrame({"id": labels, "outcome": np.where(t.warn, "pass", "fail")})
    for k, data in [
        ("outcomes.csv", t),
        ("results.csv.gz", details),
        ("summary.csv", summary),
        *files.items(),
    ]:
        s.save(folder / k, data, check)
    s.save(round_path / "outcomes.csv", report, check)


def run(folder, check):
    wells = measured(folder)
    a, v, z, top = b.frozen()
    parents = target(wells)
    t = merge(v, parents)
    names = z.columns.drop(["key", "fraction"]).tolist()
    summary = pd.concat(
        [overview(t, z, names, f, PRIMARY, top) for f in m.FRACTIONS], ignore_index=True
    )
    extra = sensitivities(t, z, top, names, wells)
    mask = extra[extra.panel.eq("full")].set_index("rule")
    np.testing.assert_allclose(
        summary[summary.fraction.eq(1)].correct, mask.loc[names, "correct"], atol=1e-13
    )
    decision = judge(t, summary)
    files = {
        "plates.csv": wells,
        "all_parents.csv": parents,
        "coverage.csv": coverage(t),
        "same.csv": overlap(a, parents),
        "sensitivity.csv.gz": extra,
        "decision.json": decision,
    }
    publish(t, top, summary, files, ROOT, ROUND, check)
    print(
        len(t),
        int(t.warn.sum()),
        int(t.severe.sum()),
        t.family[t.warn].nunique(),
        decision["advance"],
    )
    print(
        summary[
            summary.fraction.eq(1)
            & summary.rule.isin(
                [PRIMARY, REF, REVERSED, REVERSE_ALL, "Chemistry only", "Count at 3.33"]
            )
        ][["rule", "correct", "low", "high", "found"]].to_string(index=False)
    )


if __name__ == "__main__":
    from pathlib import Path

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.folder, a.check)
