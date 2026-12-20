"""Repeat a known bone warning comparison after changing whole-family assignments."""

import argparse
import gzip
import json
from dataclasses import replace

import numpy as np
import pandas as pd

import warning_fit as fit
import warning_model as m
import warning_sources as s

ROOT = s.HERE / "repeats"
HISTORY = ROOT / "models"
RUNS = tuple(range(1, 13))
ARMS = {"all": 16, "without generated profile": 14, "without CellGemma": 8}
ORIGINAL = "Original best"
RULES = [
    m.MAIN,
    *m.SEPARATE,
    ORIGINAL,
    "Example mean",
    "Random search",
    "Local search",
    m.FITTED,
    "Average",
    "Negative average",
]


def assign(t, run):
    if not run:
        return t.fold.to_numpy()
    sizes = t.groupby("family").size()
    order = np.random.default_rng(m.SEED + run).permutation(sizes.index.to_numpy())
    load = np.zeros(4, int)
    held = {}
    for family in order:
        j = int(load.argmin())
        load[j] += sizes[family]
        held[family] = j
    return t.family.map(held).to_numpy(int)


def receipt():
    return {
        "version": fit.pg.RELEASE,
        "plan": s.stamp(s.HERE / "REPEATS_PLAN.md"),
        "fit": s.stamp(s.HERE / "repeat_fit.py"),
        "original": s.stamp(s.OUT / "lock.json"),
        "groups": s.stamp(ROOT / "partitions.csv"),
    }


def prepare(check=False):
    t, _q = fit.frozen()
    if s.D != "osteo" or len(t) != 79 or t.family.nunique() != 50:
        raise ValueError("Changed panel")
    study = fit.study(t)
    for k in range(s.SPLITS):
        fit.fit_one(t, study, k, 1.0, True, False)
    meta = t[["key", "family", "order", "fold"]].copy()
    sizes = []
    for run in RUNS:
        g = assign(t, run)
        meta[f"g{run}"] = g
        for k in range(4):
            sizes.append(
                {
                    "run": run,
                    "fold": k,
                    "n": int((g == k).sum()),
                    "families": t.family[g == k].nunique(),
                }
            )
    s.save(ROOT / "partitions.csv", meta, check)
    sizes = pd.DataFrame(sizes)
    s.save(ROOT / "sizes.csv", sizes, check)
    s.save(ROOT / "inputs.json", receipt(), check)
    print("Minimum group sizes", sizes.n.min(), sizes.families.min(), flush=True)


def path(run, k, arm):
    return HISTORY / f"run-{run:02d}-fold-{k}-features-{ARMS[arm]}.json.gz"


def model(log, refit):
    if refit:
        return fit.pg.train
    return fit.replay(log)


def reduce(x, z, n):
    if x.shape[1] != 16 or z.shape[1] != 16 or n not in ARMS.values():
        raise ValueError("Invalid comparison")
    a = x.copy()
    b = z.copy()
    a[:, n:] = 0
    b[:, n:] = 0
    return a, b


def train(t, study, run, k, refit, check):
    tr, te = study.split(k, 1.0)
    y = fit.labels(t.key.iloc[tr])
    inner, outer = study.data(tr, y, te)
    ab = m.pairs(study.group[tr], study.family[tr], y)
    for arm, n in ARMS.items():
        file = path(run, k, arm)
        x, z = reduce(inner, outer, n)
        fresh = refit and (not file.exists() or check)
        old = None if fresh else json.loads(gzip.decompress(file.read_bytes()))
        prefs, log = m.search(x, ab, model(old, fresh))
        log.update(
            run=run,
            group=k,
            arm=arm,
            keys=t.key.iloc[te].tolist(),
            inputs=s.stamp(ROOT / "inputs.json"),
        )
        s.save(file, log, check or not fresh)
        if not all(np.isfinite(v).all() for v in prefs.values()):
            raise ValueError(f"Incomplete fit in {file}")
        scores = {name: z @ v for name, v in prefs.items()}
        scores[m.FITTED] = m.linear(x[:, :n], y, z[:, :n])
        scores["Average"] = z[:, :n].mean(1)
        scores["Negative average"] = -scores["Average"]
        if set(scores) != set(RULES):
            raise ValueError("Missing rule")
        a = pd.DataFrame(scores, columns=RULES).assign(
            run=run, arm=arm, fold=k, key=t.key.iloc[te].tolist()
        )
        print(run, k, arm, ",".join(v["status"] for v in log["runs"]), flush=True)
        yield a


def one(t, study, run, refit, check):
    groups = assign(t, run)
    data = replace(study, group=groups)
    data.validate()
    return pd.concat(
        [z for k in range(4) for z in train(t, data, run, k, refit, check)],
        ignore_index=True,
    )


def selections(q):
    out = []
    for (run, arm), x in q.groupby(["run", "arm"]):
        if x.fold.value_counts().min() < 5:
            continue
        for name in RULES:
            z = (
                x.sort_values(["fold", name, "key"], ascending=[True, False, True])
                .groupby("fold")
                .head(m.N)
            )
            out.append(
                z[["run", "arm", "fold", "key"]].assign(
                    rule=name, rank=z.groupby("fold").cumcount() + 1
                )
            )
    return pd.concat(out, ignore_index=True)


def lock():
    files = [path(r, k, h) for r in RUNS for k in range(s.SPLITS) for h in ARMS]
    if set(files) != set(HISTORY.glob("*.json.gz")):
        raise ValueError("Unregistered draw set")
    files += [
        ROOT / f
        for f in [
            "inputs.json",
            "partitions.csv",
            "sizes.csv",
            "predictions.csv.gz",
            "choices.csv.gz",
        ]
    ]
    return {str(f.relative_to(ROOT)): s.stamp(f) for f in files}


def frozen():
    if lock() != json.loads(
        (ROOT / "lock.json").read_text()
    ) or receipt() != json.loads((ROOT / "inputs.json").read_text()):
        raise ValueError("Changed predictions")
    t, _ = fit.frozen()
    q = s.table(ROOT / "predictions.csv.gz")
    if not np.isfinite(q[RULES]).all().all():
        raise ValueError("Missing scores")
    for run in RUNS:
        expected = assign(t, run)
        for arm in ARMS:
            a = q[(q.run == run) & (q.arm == arm)].sort_values("key")
            if a.key.tolist() != t.key.tolist() or not np.array_equal(a.fold, expected):
                raise ValueError("Bad test assignment")
    if len(q) != len(RUNS) * len(t) * len(ARMS):
        raise ValueError("Changed row count")
    pd.testing.assert_frame_equal(selections(q), s.table(ROOT / "choices.csv.gz"))
    return t, q


def main(repeats, refit, check):
    if receipt() != json.loads((ROOT / "inputs.json").read_text()):
        raise ValueError("Training setup changed")
    t, _ = fit.frozen()
    study = fit.study(t)
    frames = [one(t, study, r, refit, check) for r in (repeats or RUNS)]
    if repeats:
        return
    q = pd.concat(frames, ignore_index=True)
    s.save(ROOT / "predictions.csv.gz", q, check)
    s.save(ROOT / "choices.csv.gz", selections(q), check)
    s.save(ROOT / "lock.json", lock(), check)
    frozen()
    print(len(q) * len(RULES), "predictions", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prepare", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--refit", action="store_true")
    p.add_argument("--repeats", type=int, nargs="+", choices=RUNS)
    a = p.parse_args()
    if a.prepare:
        prepare(a.check)
    else:
        main(a.repeats, a.refit, a.check)
