"""Replay the registered searches and lock equal-size lists before looking at later grades."""

import argparse
import json

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import control_train as fit
    from control_train import (
        FEATURES,
        HERE,
        JOBS,
        PARTS,
        PLAN,
        P,
        bank,
        it,
        original,
        save,
        stamp,
    )
with local_imports():
    import prior_rank as earlier
    from prior_rank import BASIC, LAB, MEAN, PG, N
require_local(fit, earlier, bank, bank.data, original, it)
PAST = "Previous ParticleGAN"
FOREST = "Weakest of three"
PAIR = "Two control product"
WEAK = "Weaker control"
TARGET = "Target alone"
SHUFFLED = "Shuffled controls"
RULES = BASIC + [MEAN, LAB, PAST, FOREST, PAIR, WEAK, TARGET]
if len(set(RULES)) != len(RULES):
    raise ValueError("Repeated rule")
LOCK = P / "lock.json"
FILES = ["scores.csv.gz", "choices.csv.gz", "weights.csv.gz", "training.csv"]
PANELS = ["screen", "reserved"]
ROOT = HERE.parents[1]
FOLDERS = {k: ROOT / "rounds" / ("2026-12-21-controls-" + k) for k in PANELS}


def metadata(name):
    base = earlier.meta()
    size = (
        "20 assignments, five per family group"
        if name == "screen"
        else "five choices from the overlapping 12 prior-use matches"
    )
    return {
        "title": "Do two control checks predict a better shortlist?",
        "endpoint": base["endpoint"],
        "design": "Retrospective, "
        + size
        + ". Do not add the two panels together. Single-screen results cannot establish bone function.",
        "source": "research/treatment/current_v17/CONTROL_PLAN.md",
    }


def previous(t):
    if json.loads((original.P / "lock.json").read_text()) != original.receipt():
        raise ValueError("Previous model changed")
    u, q = earlier.frozen()
    z = bank.read(
        original.P / "scores.csv.gz", usecols=["key", "fold", "fraction", original.ORD]
    )
    if z.duplicated(["key", "fraction"]).any():
        raise ValueError("Repeated prior score")
    table = {}
    for job, (f, sh) in JOBS.items():
        if sh:
            continue
        a = z[z.fraction.eq(f)].set_index("key", verify_integrity=True).loc[t.key]
        b = q[q.job.eq(job) & q.method.eq(PG) & q.roster.eq("reserved")].set_index(
            "key", verify_integrity=True
        )
        if (
            set(b.index) != set(u.key)
            or len(a) != len(t)
            or not np.array_equal(a.fold, t.fold)
        ):
            raise ValueError("Missing earlier score")
        table[job] = {"screen": a[original.ORD], "reserved": b.score}
    return table


def alternatives(b, z, w, prior, lab):
    if not np.isfinite(z).all() or z.shape != (len(b), 16):
        raise ValueError("Invalid scores")
    x = fit.control_inputs(b)
    a = x[:, :5].mean(1)
    h = x[:, 5:10].mean(1)
    target = b[["Requirement 624132 " + m for m in fit.FIELDS]].to_numpy(float)
    values = {key: z @ w[key] for key in BASIC}
    values.update(
        {
            MEAN: z.mean(1),
            LAB: lab,
            PAST: prior.loc[b.key].to_numpy(float),
            FOREST: b["Minimum Full forest"].to_numpy(float),
            PAIR: a * h,
            WEAK: np.minimum(a, h),
            TARGET: target.mean(1),
        }
    )
    if list(values) != RULES or not np.isfinite(np.stack(list(values.values()))).all():
        raise ValueError("Changed list")
    return values


def one(t, allowed, part, prior):
    scores = []
    weights = []
    logs = []
    name = "reserved" if part == "reserved" else "screen"
    for job, (f, sh) in JOBS.items():
        args, z, b = fit.inputs(t, allowed, part, job)
        w, log = fit.train_one(part, job, args)
        logs.append(
            log.assign(job=job, part=part, train=len(args[-1]), both=args[-1].sum())
        )
        for rule, x in w.items():
            if (
                x.shape != (16,)
                or not np.isfinite(x).all()
                or x.min() < 0
                or abs(x.sum() - 1) > 1e-12
            ):
                raise ValueError("Not a mixture")
            weights.append(
                {
                    "part": part,
                    "job": job,
                    "rule": rule,
                    **dict(zip(FEATURES, x, strict=True)),
                }
            )
        u = t.iloc[b.idx].reset_index(drop=True)
        if not u.key.equals(b.key):
            raise ValueError("Held order")
        if sh:
            shuffled = pd.Series(z @ w[PG], index=b.key)
            continue
        s = alternatives(b, z, w, prior[job][name], earlier.first(u))
        base = u[["key", "sid", "family"]].assign(
            panel=name,
            group=part,
            job=job,
            id="SID " + u.sid.astype(str) + " (" + u.key + ")",
        )
        scores.append(pd.concat([base, pd.DataFrame(s)], axis=1))
    frame = pd.concat(scores, ignore_index=True)
    frame[SHUFFLED] = frame.key.map(shuffled).where(frame.job.eq("all"))
    return frame, pd.DataFrame(weights), pd.concat(logs, ignore_index=True)


def methods(job):
    if job not in JOBS or job == "shuffled":
        raise ValueError("No ranking for this job")
    return RULES + ([SHUFFLED] if job == "all" else [])


def rank(a, method):
    if a.empty or not a.key.is_unique or not np.isfinite(a[method]).all():
        raise ValueError("Invalid ranking")
    return a.sort_values([method, "key"], ascending=[False, True])


def choices(z):
    rows = []
    for (panel, g, job), a in z.groupby(["panel", "group", "job"]):
        for m in methods(job):
            top = rank(a, m).iloc[:N]
            if len(top) != N:
                raise ValueError("Incomplete list")
            rows.append(
                top[["panel", "group", "job", "key", "id", "family"]].assign(
                    method=m, rank=np.arange(1, N + 1), score=top[m]
                )
            )
    return pd.concat(rows, ignore_index=True)


def picks(c, name):
    q = c[c.panel.eq(name) & c.job.eq("all")]
    out = {
        m: a.sort_values(["group", "rank"]).id.tolist() for m, a in q.groupby("method")
    }
    k = N * (4 if name == "screen" else 1)
    if set(out) != set(methods("all")) or any(
        len(v) != k or len(set(v)) != k for v in out.values()
    ):
        raise ValueError("Unequal slots")
    return out


def receipt():
    files = [
        PLAN,
        HERE / "control_train.py",
        HERE / "control_rank.py",
        HERE / "prior_fit.py",
        HERE / "prior_rank.py",
        HERE / "component_data.py",
        HERE / "iteration_search.py",
        HERE / "ridge_train.py",
        bank.BANK,
        earlier.LOCK,
        bank.data.P / "inputs.json",
        original.P / "lock.json",
        *[P / n for n in FILES],
        *[fit.file(part, j) for j in JOBS for part in PARTS],
        *[q / v for q in FOLDERS.values() for v in ["picks.json", "round.json"]],
    ]
    return {
        "plan": "54ab9a7fe64d21ee6e4b2a1b71dace0463629189",
        "files": {str(f.relative_to(ROOT)): stamp(f) for f in files},
    }


def frozen():
    t, a = fit.frozen()
    if receipt() != json.loads(LOCK.read_text()):
        raise ValueError("Shortlist changed")
    z = bank.table(P / "scores.csv.gz", dtype={"group": str})
    c = choices(z)
    save(P / FILES[1], c, True)
    for name, folder in FOLDERS.items():
        save(folder / "picks.json", picks(c, name), True)
        q = z[z.panel.eq(name)]
        expected = t if name == "screen" else t[a.held]
        for job in ["quarter", "half", "all"]:
            keys = q[q.job.eq(job)].key
            if not keys.is_unique or set(keys) != set(expected.key):
                raise ValueError("Different compounds")
    return t, a, z


def run(check):
    t, a = fit.frozen()
    prior = previous(t)
    frames = [one(t, a, part, prior) for part in PARTS]
    z, w, r = [
        pd.concat(parts, ignore_index=True) for parts in zip(*frames, strict=True)
    ]
    c = choices(z)
    for name, item in zip(FILES, [z, c, w, r], strict=True):
        save(P / name, item, check)
    for k, folder in FOLDERS.items():
        save(folder / "round.json", metadata(k), check)
        save(folder / "picks.json", picks(c, k), check)
    save(LOCK, receipt(), check)
    frozen()
    print(len(z), len(c), len(w), len(r))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
