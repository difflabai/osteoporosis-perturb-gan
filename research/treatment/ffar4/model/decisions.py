"""Stable exposure identification and directional projections for fixed functional comparators."""

import itertools

import numpy as np
import pandas as pd

from probes import ACY, ASSAY, HERE, SEED, TUG, save


def normalize(v):
    a = np.asarray(v, dtype=float)
    assert a.ndim == 2 and np.isfinite(a).all()
    d = np.linalg.norm(a, axis=0)
    return a / np.where(d > 1e-12, d, 1)


def centered(z):
    x = z - z.mean(axis=1, keepdims=True)
    return normalize(x)


def options(task):
    if task == "osteoclast":
        return {"TUG-891": ["TUG-891@" + u for u in TUG]}
    return {name: [name + "@" + u for u in ACY] for name in ("ACY-1083", "compound 21")}


def recovery(task, samples):
    rows = []
    for profile, by in samples.items():
        assert set(by) == set(SEED)
        for name, keys in {**options(task), "all": sorted(by[SEED[0]].columns)}.items():
            for s in SEED:
                ref = by[s].loc[:, keys]
                others = [by[t].loc[:, keys] for t in SEED if t != s]
                assert all(x.index.equals(ref.index) for x in others)
                held = centered(ref.to_numpy())
                mean = centered(np.mean([x.to_numpy() for x in others], axis=0))
                z = held.T @ mean
                for i, k in enumerate(keys):
                    order = np.flatnonzero(z[i] >= z[i].max() - 1e-12)
                    pick = keys[order.item()] if len(order) == 1 else "tie"
                    rows.append(
                        {
                            "profile": profile,
                            "seed": s,
                            "group": name,
                            "key": k,
                            "options": len(keys),
                            "matched": pick,
                            "self": z[i, i],
                            "best_other": np.delete(z[i], i).max(),
                            "correct": pick == k,
                        }
                    )
    return pd.DataFrame(rows)


def score(frame, vector):
    table = vector.to_frame() if vector.ndim == 1 else vector
    use = frame.index.intersection(table.index)
    assert len(use) > 0 and frame.index.is_unique and table.index.is_unique
    sim = normalize(frame.loc[use].to_numpy()).T @ normalize(table.loc[use].to_numpy())
    return sim.mean(axis=1), len(use)


def projections(samples, refs):
    grouped = {}
    for p, by in samples.items():
        keys = sorted(by[SEED[0]].columns)
        layers = {
            "mean": SEED,
            **{f"only_{s}": [s] for s in SEED},
            **{f"omit_{s}": [t for t in SEED if t != s] for s in SEED},
        }
        for subset, keep in layers.items():
            frame = sum(by[k][keys] for k in keep) / len(keep)
            assert frame.shape[1] == 8 and np.isfinite(frame.to_numpy()).all()
            for name, vector in refs[p].items():
                values, n = score(frame, vector)
                for key, x in zip(keys, values, strict=True):
                    grouped[p, subset, name, key] = [x, n]
    return pd.DataFrame(
        [
            {
                "profile": p,
                "seed_set": s,
                "rule": rule,
                "key": k,
                "score": x,
                "genes": n,
            }
            for (p, s, rule, k), (x, n) in grouped.items()
        ]
    )


def aggregate(table):
    rows = []
    masks = {"full": table.seed_set == "mean"}
    for profile in table.profile.unique():
        masks["omit_" + profile] = (table.profile != profile) & (
            table.seed_set == "mean"
        )
    for seed in SEED:
        masks[f"omit_{seed}"] = table.seed_set == f"omit_{seed}"
    for name, keep in masks.items():
        df = table[keep].groupby(["rule", "key"], as_index=False).score.mean()
        df["check"] = name
        rows.append(df)
    return pd.concat(rows, ignore_index=True)


def decisions(task, ranking, repeat):
    blocks = []
    for (rule, case), x in ranking.groupby(["rule", "check"]):
        q = x.set_index("key").score
        row = {"rule": rule, "check": case}
        for drug, keys in options(task).items():
            values = q.loc[keys].values
            row[drug + "_pairs"] = sum(
                int(values[i] < values[j] - 1e-12)
                for i, j in itertools.combinations(range(len(keys)), 2)
            )
            row[drug + "_high_positive"] = values[-1] > 0
        if task == "basal":
            row["control"] = q["quercetin@1"] > q["triciribine@0.5"] + 1e-12
            row["qualifies"] = (
                row["control"]
                and row["ACY-1083_pairs"] == 3
                and row["ACY-1083_high_positive"]
                and row["compound 21_pairs"] == 3
            )
        else:
            row["both_above_905"] = (
                min(q["TUG-891@10"], q["TUG-1197@10"]) > q["TUG-905@10"] + 1e-12
            )
            row["qualifies"] = row["both_above_905"]
        blocks.append(row)
    limits = pd.DataFrame(blocks)
    per_level = (
        repeat[repeat.group != "all"]
        .groupby(["group", "key"], as_index=False)
        .agg(hits=("correct", "sum"), total=("correct", "size"))
    )
    expected = 6 if task == "osteoclast" else 12
    assert (
        len(per_level) == 3 * len(options(task)) and (per_level.total == expected).all()
    )
    paired = limits.loc[limits.rule.isin(["v17", "direct"])]
    assert len(paired) == 2 * (1 + expected // 3 + len(SEED))
    stable = (per_level.hits == per_level.total).all()
    verdict = pd.DataFrame(
        [
            {
                "all_retrieved": stable,
                "all_direction_checks": paired.qualifies.all(),
                "supports_dose_comparison": stable and paired.qualifies.all(),
            }
        ]
    )
    return limits, per_level, verdict


def bone_ranking(dest, ranking, write):
    keys = [k + "@10" for k in ASSAY]
    x = ranking[ranking.key.isin(keys)].copy()
    x["name"] = x.key.str.split("@").str[0]
    x = x[["check", "rule", "name", "score"]]
    a = pd.read_csv(HERE / "abundance.csv")
    assert list(a.name) == ASSAY and a.available.all()
    a = (
        a[["name", "mean"]]
        .rename(columns={"mean": "score"})
        .assign(check="full", rule="target")
    )
    ties = a.copy().assign(rule="constant", score=0.0)
    scores = pd.concat([x, a, ties], ignore_index=True)
    g = scores.groupby(["rule", "check"])
    assert g.size().eq(4).all()
    scores["rank"] = g.score.rank(method="average", ascending=False)
    scores["pick"] = scores["rank"] == 1
    save(dest, "forecast.csv", scores, write)
    print(
        scores[scores.check == "full"]
        .pivot(index="name", columns="rule", values="rank")
        .to_string()
    )


def evaluate(task, dest, samples, qa, refs, write):
    assert set(refs) == set(samples)
    if task == "osteoclast":
        gradients = pd.read_csv(HERE / "function.csv.gz", index_col="gene")
        assert gradients.shape[1] == 3
        refs = {p: {**group, "erosion": gradients} for p, group in refs.items()}
    repeat = recovery(task, samples)
    scores = projections(samples, refs)
    ranking = aggregate(scores)
    checks, counts, verdict = decisions(task, ranking, repeat)
    for key, z in [
        ("decoding", qa),
        ("projections", scores),
        ("priorities", ranking),
        ("retrieval", repeat),
        ("checks", checks),
        ("identification", counts),
        ("decision", verdict),
    ]:
        save(dest, key + ".csv", z, write)
    if task == "osteoclast":
        bone_ranking(dest, ranking, write)
    print(counts.to_string(index=False))
    print(checks[checks["check"] == "full"].to_string(index=False))
    print(verdict.to_string(index=False))
