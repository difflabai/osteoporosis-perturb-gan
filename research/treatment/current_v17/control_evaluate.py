"""Open the later records only after verifying both signed rosters."""

import argparse
import json

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import control_rank as rank
    from control_rank import (
        FOREST,
        HERE,
        PAST,
        PG,
        SHUFFLED,
        TARGET,
        N,
        P,
        bank,
        it,
        save,
        stamp,
    )
with local_imports():
    import prior_evaluate as prior
    from prior_evaluate import BOOT, NO, OPEN, SEED, YES, fm
require_local(rank, prior, prior.screen, bank, fm)
FILES = [
    "calls.csv.gz",
    "summary.csv",
    "groups.csv",
    "selected.csv.gz",
    "prior.csv",
    "fits.csv",
    "decision.json",
]
REPORT = P / "evaluation.json"
CHECKS = [
    "target",
    "comparison",
    "health",
    "both",
    "complete",
    "unresolved",
    "initial_and_complete",
    "clean_no_target",
]


def answers(t):
    v, calls = prior.outcomes(t)
    a = calls.pivot(index="sid", columns="aid", values="call").loc[
        v.sid, bank.data.LATER
    ]
    x, y, z = a.eq(YES).to_numpy().T
    if not np.array_equal(x & y & z, v.result.eq(YES)):
        raise ValueError("Different pass rule")
    return v[["key", "sid", "family", "fold", "id", "revised", "result"]].assign(
        target=x,
        comparison=y,
        health=z,
        both=y & z,
        complete=x & y & z,
        unresolved=v.result.eq(OPEN),
        initial_and_complete=x & y & z & v.revised.eq(YES),
        clean_no_target=y & z & a[624132].eq(NO).to_numpy(),
    )


def indices(frame, methods):
    if (
        not frame.index.equals(pd.RangeIndex(len(frame)))
        or frame.empty
        or not frame.key.is_unique
    ):
        raise ValueError("Frame order")
    return [
        (g, np.column_stack([rank.rank(a, m).index for m in methods]))
        for g, a in frame.groupby("group")
    ]


def paired(frame, orders):
    if any(len(r) < N for g, r in orders):
        return np.full((2, orders[0][1].shape[1]), np.nan), 0
    counts, idx = fm.resamples(frame, "family", len(orders) > 1, BOOT, SEED)
    hits, ok = fm.weighted_hits(counts, idx, frame.complete.to_numpy(), orders, N)
    if not ok.any():
        return np.full((2, hits.shape[1]), np.nan), 0
    gains = hits[ok, :1] - hits[ok]
    return np.quantile(gains, [0.025, 0.975], axis=0), int(ok.sum())


def describe(v):
    out = {k: int(v[k].sum()) for k in CHECKS}
    out.update(
        picks=len(v),
        families=v.family.nunique(),
        passing_families=v.family[v.complete].nunique(),
        missed_target=len(v) - out["target"],
    )
    return out


def results(frame, panel, job, selection):
    if panel not in rank.PANELS or selection not in ["any", "first"]:
        raise ValueError("Unknown analysis")
    a = frame if selection == "any" else frame[frame.revised.eq(YES)]
    a = a.reset_index(drop=True)
    methods = rank.methods(job)
    if PG != methods[0]:
        raise ValueError("Reference changed")
    rows = []
    groups = []
    selected = []
    if a.empty:
        return [], [], []
    order = indices(a, methods)
    if set(a.group) != set(frame.group):
        raise ValueError("No eligible rows for an entire group")
    limits, reps = (
        paired(a, order) if job == "all" else (np.full((2, len(methods)), np.nan), 0)
    )
    got = np.vstack([r[:N] for g, r in order])
    ref = a.iloc[got[:, 0]]
    for i, m in enumerate(methods):
        info = {"panel": panel, "selection": selection, "job": job, "method": m}
        v = a.iloc[got[:, i]]
        plus = ref[~ref.key.isin(v.key)]
        minus = v[~v.key.isin(ref.key)]
        gain = int(ref.complete.sum() - v.complete.sum())
        row = dict(
            **info,
            eligible=len(a),
            **describe(v),
            overlap=len(v) - len(minus),
            gain=gain,
            worst=gain - minus.unresolved.sum(),
            best=gain + plus.unresolved.sum(),
            lo=limits[0, i],
            hi=limits[1, i],
            resamples=reps,
        )
        diff = []
        for g, r in order:
            b = a.iloc[r[:N, i]]
            d = int(a.complete.iloc[r[:N, 0]].sum() - b.complete.sum())
            diff.append(d)
            groups.append(dict(**info, group=g, eligible=len(r), **describe(b), gain=d))
            selected.append(
                b[
                    ["key", "sid", "family", "group", "result", "revised", *CHECKS]
                ].assign(**info, rank=np.arange(1, len(b) + 1))
            )
        rows.append(
            dict(**row, wins=sum(x > 0 for x in diff), losses=sum(x < 0 for x in diff))
        )
    return rows, groups, selected


def assess(summary):
    main = summary[(summary.panel == "screen") & (summary.job == "all")]
    a = main[main.selection.eq("any")].set_index("method", verify_integrity=True)
    b = main[main.selection.eq("first")].set_index("method", verify_integrity=True)
    ok = {}
    for k in [FOREST, PAST]:
        q = a.loc[k]
        ok[k] = {
            "more": bool(q.gain > 0),
            "families": bool(a.loc[PG].passing_families >= q.passing_families),
            "wins": bool(q.wins >= 3),
            "first": bool(b.loc[k].gain > 0),
            "lower": bool(q.lo > 0),
        }
    reasons = {
        "own_start": bool(a.loc[it.BASE].gain > 0),
        "shuffled": bool(a.loc[SHUFFLED].gain > 0),
    }
    return {
        "comparisons": ok,
        "controls": reasons,
        "advance": all(all(v.values()) for v in ok.values()) and all(reasons.values()),
    }


def fits():
    rows = []
    for part in rank.PARTS:
        for j in rank.JOBS:
            x = it.read(rank.fit.file(part, j))
            for key, v in x["runs"].items():
                rows.append(
                    {
                        "group": part,
                        "job": j,
                        "run": key,
                        "status": v["status"],
                        "retries": v["monitor"]["retries"],
                        "steps": max(k["step"] for k in v["steps"]),
                    }
                )
    return pd.DataFrame(rows)


def receipt():
    paths = [
        rank.LOCK,
        HERE / "control_evaluate.py",
        HERE / "prior_evaluate.py",
        HERE / "family_metrics.py",
        *[P / v for v in FILES],
        *[folder / "outcomes.csv" for folder in rank.FOLDERS.values()],
    ]
    return {str(p.relative_to(rank.ROOT)): stamp(p) for p in paths}


def frozen():
    if receipt() != json.loads(REPORT.read_text()):
        raise ValueError("Results changed")
    return bank.table(P / "summary.csv"), bank.table(P / "prior.csv")


def run(check):
    t, allowed, z = rank.frozen()
    calls = answers(t)
    rows = []
    groups = []
    lists = []
    for name, folder in rank.FOLDERS.items():
        rows_used = calls if name == "screen" else calls[allowed.held]
        graded = rows_used[["id", "result"]].rename(columns={"result": "outcome"})
        save(folder / "outcomes.csv", graded, check)
        for job in ["quarter", "half", "all"]:
            f = z[z.panel.eq(name) & z.job.eq(job)]
            linked = f.merge(
                rows_used,
                on=["key", "sid", "family", "id"],
                how="inner",
                validate="one_to_one",
            )
            if len(linked) != len(rows_used) or len(linked) != len(f):
                raise ValueError("Failed to match the screen")
            for view in ["any", "first"]:
                x, y, h = results(linked, name, job, view)
                rows += x
                groups += y
                lists += h
    s = pd.DataFrame(rows)
    g = pd.DataFrame(groups)
    v = pd.concat(lists, ignore_index=True)
    reserved = z[z.panel.eq("reserved") & z.job.eq("all")]
    prev = bank.read(bank.P / "candidates.csv")[["key", "display"]].merge(
        calls, on="key", validate="one_to_one"
    )
    for method in [PG, PAST, FOREST, it.BASE, TARGET, rank.PAIR]:
        seq = rank.rank(reserved, method).key
        prev[method] = prev.key.map(dict(zip(seq, range(1, len(seq) + 1), strict=True)))
    prev = prev.sort_values(PG)
    d = assess(s)
    a = fits()
    for path, data in zip(FILES, [calls, s, g, v, prev, a, d], strict=True):
        save(P / path, data, check)
    save(REPORT, receipt(), check)
    frozen()
    print(
        s[s.method.eq(PG)][
            [
                "panel",
                "selection",
                "job",
                "picks",
                "target",
                "both",
                "complete",
                "passing_families",
            ]
        ].to_string(index=False)
    )
    print(d)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
