"""Train for clean comparison and cell-health checks on other families only."""

import argparse
import json
from pathlib import Path

import numpy as np

from iteration_scope import local_imports, require_local

with local_imports():
    import prior_search as prior
    from prior_search import HERE, JOBS, D, active, bank, it, original, save, stamp
require_local(bank, prior, original, active, original.new, it)
data = bank.data
P = HERE / "control_filter"
PLAN = HERE / "CONTROL_PLAN.md"
PARTS = [str(i) for i in range(4)] + ["reserved"]
FIELDS = list(data.MODELS)
COMP = "Requirement 624133 "
HEALTH = "Requirement 624134 "
FEATURES = [prefix + m for prefix in [COMP, HEALTH, "Paired "] for m in FIELDS] + [
    "Control product"
]
if (
    D != "osteo"
    or data.LATER != [624132, 624133, 624134]
    or [a.split(" ", 1)[1] for a in it.FEATURES[:-1]] != FIELDS * 3
    or len(FEATURES) != 16
):
    raise ValueError("Wrong controls or starts")


def control_inputs(row):
    a, b = [
        row[[prefix + m for m in FIELDS]].to_numpy(float) for prefix in [COMP, HEALTH]
    ]
    x = np.column_stack([a, b, a * b, a.mean(1) * b.mean(1)])
    if (
        x.shape != (len(row), 16)
        or not np.isfinite(x).all()
        or x.min() < 0
        or x.max() > 1 + 1.0e-10
    ):
        raise ValueError("Invalid control probability")
    return x


def groups(t, allowed, part, f):
    if part == "reserved":
        return bank.train_rows(allowed, f)
    if part not in PARTS:
        raise ValueError("Unknown group")
    k = int(part)
    train = np.zeros(len(t), bool)
    for g in sorted(set(t.fold) - {k}):
        ix = t.fold.eq(g)
        orders = np.unique(t.order[ix])
        train |= (ix & t.order.le(orders[int(np.ceil(len(orders) * f)) - 1])).to_numpy()
    tr, te = np.flatnonzero(train), np.flatnonzero(t.fold.eq(k))
    if (
        not len(te)
        or set(t.fold.iloc[tr]) != set(range(4)) - {k}
        or set(t.family.iloc[tr]) & set(t.family.iloc[te])
    ):
        raise ValueError("Family overlap")
    return tr, te


def source(part, job):
    if part not in PARTS or job not in JOBS:
        raise ValueError("Unregistered split")
    return (
        bank.path(job) if part == "reserved" else data.filename(int(part), *JOBS[job])
    )


def inputs(t, allowed, part, job):
    f, shuf = JOBS[job]
    tr, te = groups(t, allowed, part, f)
    q = bank.read(source(part, job))
    bank.verify_rows(q, t, tr, te)
    a, b = q[q.training], q[~q.training].reset_index(drop=True)
    x, z = control_inputs(a), control_inputs(b)
    g = t.fold.iloc[tr].to_numpy()
    flags = bank.targets(t, tr)
    if shuf:
        flags = data.scramble(g, flags, 4 if part == "reserved" else int(part))
    y = flags[:, 2] & flags[:, 3]
    if (
        not q.key[q.training].is_monotonic_increasing
        or not b.key.is_monotonic_increasing
        or len(y) != len(x)
        or not np.array_equal(t.key.iloc[te], b.key)
    ):
        raise ValueError("Check tie order")
    return (
        (it.m.midrank(x, x), g, t.family.iloc[tr].to_numpy(), y),
        it.m.midrank(x, z),
        b,
    )


def frozen():
    u, allowed, t = prior.frozen_inputs()
    if (
        len(t) != 1476
        or len(u) != 12
        or json.loads((data.P / "inputs.json").read_text()) != data.manifest()
    ):
        raise ValueError("Changed score archive")
    if t.groupby("family").fold.nunique().max() != 1 or not np.array_equal(
        t.key, allowed.key
    ):
        raise ValueError("Invalid family map")
    return t, allowed


def file(part, job):
    source(part, job)
    return P / "draws" / (part + "-" + job + ".json.gz")


def train_one(part, job, inputs, train=False, check=True):
    store = file(part, job)
    pending = {} if train else it.read(store)["runs"].copy()

    def generate(key, a, seed):
        rec = (
            original.new.retrain(it, a, seed, False, original.PACKAGE)
            if train
            else pending.pop(key)
        )
        original.new.check_inputs(rec, it.mix.digest(a), seed)
        original.monitor_summary(rec, False)
        if train:
            print(
                D, part, job, key, rec["status"], rec["monitor"]["retries"], flush=True
            )
        if rec["status"] != "completed":
            if (
                rec["status"] not in ["LinAlgError", "nonfinite"]
                or not 1 <= rec["failed_at"] <= 1200
            ):
                raise ValueError("Unrecognized fit failure")
            return rec, None
        if [int(a["step"]) for a in rec["steps"]] != [0, 300, 750, 1200]:
            raise ValueError("Wrong update budget")
        v = np.array([s["raw"] for s in rec["steps"]])
        if v.shape != (4, 24, 16) or not np.isfinite(v).all():
            raise ValueError("Invalid proposals")
        return rec, v[-1]

    winner, audit, log = it.optimize(*inputs, generate)
    if (
        pending
        or len(audit["runs"]) != 14
        or set(audit["runs"])
        != {
            str(seed + 10000 * i) + "-" + m
            for seed in it.m.SEEDS
            for m in [it.PG, it.FIXED]
            for i in range(0 if m == it.PG else 1, 4)
        }
    ):
        raise ValueError("Different search budget")
    audit.update(
        study=D,
        job=job,
        wheel=active.WHEEL_SHA256,
        package=original.PACKAGE,
        part=part,
        features=FEATURES,
        source=stamp(source(part, job)),
        plan=stamp(PLAN),
        code=stamp(HERE / "control_train.py"),
        target=it.mix.digest(inputs[-1]),
        scores=it.mix.digest(inputs[0]),
    )
    save(store, audit, check or not train)
    return winner, log


def run(wheel, part, only, check, inspect):
    active.audit(wheel)
    t, allowed = frozen()
    for which in part or PARTS:
        for job in only or JOBS:
            args, z, _ = inputs(t, allowed, which, job)
            print(which, job, len(args[0]), len(z), args[-1].sum(), flush=True)
            if not inspect:
                train_one(which, job, args, True, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("--part", nargs="+", choices=PARTS)
    parser.add_argument("--only", nargs="+", choices=list(JOBS))
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--inspect", action="store_true")
    run(**vars(parser.parse_args()))
