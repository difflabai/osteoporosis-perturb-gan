"""Compare proposal and input choices under twelve fixed chemical-family partitions."""

import argparse
import json

import numpy as np
import pandas as pd

import repeat_fit as r
import warning_eval as ev
import warning_sensitivity as ws
from repeat_fit import ROOT, m, s

MAIN = ("all", m.MAIN)
INPUTS = list(r.ARMS)[1:]
BASELINES = [r.ORIGINAL, "Example mean", "Random search", "Local search", m.FITTED]
KEYS = [(arm, rule) for arm in r.ARMS for rule in r.RULES]
TARGETS = ["original", "initial", "day 14", "low bars", "high bars", "ALP observed"]
DRAWS = 10000


def weights(families, draws):
    uniq, index = np.unique(families, return_inverse=True)
    w = np.random.default_rng(m.SEED).multinomial(
        len(uniq), np.ones(len(uniq)) / len(uniq), size=draws
    )
    return w[:, index]


def bootstrap(w, i, j, credit):
    pair = w[:, i] * w[:, j]
    total = pair.sum(1)
    out = np.full((len(w), credit.shape[1]), np.nan)
    good = total > 0
    out[good] = pair[good] @ credit / total[good, None]
    return out


def assigned(q, run, keys):
    x = q[q.run == run]
    tables = []
    fold = None
    for arm in r.ARMS:
        z = x[x.arm == arm].sort_values("key")
        if not keys.equals(z.key.reset_index(drop=True)):
            raise ValueError("Incorrect key order")
        if fold is not None:
            np.testing.assert_array_equal(z.fold.to_numpy(), fold)
        else:
            fold = z.fold.to_numpy()
        tables.append(z[r.RULES].to_numpy(float))
    if fold is None or min(np.bincount(fold, minlength=s.SPLITS)) < m.N:
        raise ValueError("Need five eligible compounds per group for 20 slots")
    score = np.column_stack(tables)
    picked = ev.top(pd.DataFrame({"fold": fold}), score, m.N)
    if not np.all(picked.sum(0) == s.SPLITS * m.N):
        raise ValueError("Selection count")
    return score, picked, fold


def compare(test, family, y, score, picked, w):
    # Secondary readings never change the original twenty selections.
    keep = np.isfinite(y)
    ix = np.flatnonzero(keep)
    i0, j0 = m.pairs(test[keep], family[keep], y[keep])
    i, j = ix[i0], ix[j0]
    if not len(i):
        raise ValueError("Empty repeated split")
    credit = ev.orientation(score, i, j)
    found = (picked[keep] & y[keep, None].astype(bool)).sum(0)
    observed = picked[keep].sum(0)
    result = credit.mean(0)
    np.testing.assert_allclose(
        result[len(r.RULES) - 1 :: len(r.RULES)]
        + result[len(r.RULES) - 2 :: len(r.RULES)],
        1.0,
        atol=1.0e-14,
    )
    return i, j, found, observed, result, bootstrap(w, i, j, credit)


def audit(t, labels):
    q = s.table("outcomes.csv")
    q = q.set_index("key", verify_integrity=True).loc[t.key].reset_index()
    c = (
        s.table("alternate_calls.csv")
        .set_index("key", verify_integrity=True)
        .loc[t.key]
    )
    if (
        not q.family.equals(t.family)
        or len(q) != 79
        or q.flag.sum() != 13
        or not q.key.is_monotonic_increasing
    ):
        raise ValueError("Outcome order changed")
    for name, y in {"original": q.flag, **ws.bone(q)}.items():
        np.testing.assert_allclose(
            c[name].to_numpy(float), np.asarray(y, dtype=float), equal_nan=True
        )
    if list(c.index) != t.key.to_list():
        raise ValueError("Key order changed")
    return q, c[labels].to_numpy(float).T


def decision(x):
    return bool(
        x["mean"] >= 0.60
        and x["wins"] >= 9
        and x["gap_low"] > 0
        and x["mean_found"] >= x["main_other_found"]
    )


def summarize(target, results, found, observed, draws):
    good = np.isfinite(draws).all(2).all(0)
    if not good.any():
        raise ValueError("Empty resampling reference")
    agg = draws[:, good].mean(0)
    i = KEYS.index(MAIN)
    rows = []
    for j, (arm, rule) in enumerate(KEYS):
        # Each paired comparison uses exactly the same family weights in all twelve splits.
        v = results[:, j]
        low, high = ev.quantiles(agg[:, j])
        dl, dh = ev.quantiles(agg[:, i] - agg[:, j])
        gap = results[:, i] - v
        rows.append(
            {
                "target": target,
                "arm": arm,
                "rule": rule,
                "mean": v.mean(),
                "low": low,
                "high": high,
                "minimum": v.min(),
                "maximum": v.max(),
                "mean_found": found[:, j].mean(),
                "min_found": found[:, j].min(),
                "max_found": found[:, j].max(),
                "choices": observed[:, j].mean(),
                "mean_gap": gap.mean(),
                "gap_low": dl,
                "gap_high": dh,
                "all_wins": int((gap > 0).sum()),
                "all_ties": int((gap == 0).sum()),
                "all_more": int((found[:, i] > found[:, j]).sum()),
                "all_equal": int((found[:, i] == found[:, j]).sum()),
                "draws": int(good.sum()),
                "skipped": int((~good).sum()),
            }
        )
    return rows


def decide(frame):
    z = frame[frame.target == "original"].set_index(
        ["arm", "rule"], verify_integrity=True
    )
    a = z.loc[MAIN]

    def ok(arm, rule):
        v = z.loc[(arm, rule)]
        return decision(
            {
                "mean": a["mean"],
                "wins": v.all_wins,
                "gap_low": v.gap_low,
                "mean_found": a.mean_found,
                "main_other_found": v.mean_found,
            }
        )

    return {
        "conditions": {arm: ok(arm, m.MAIN) for arm in INPUTS},
        "proposal_wins": {key: ok("all", key) for key in BASELINES},
        "credit_proposal": all(ok("all", key) for key in BASELINES),
    }


def records(t, outcome, q, check):
    original = s.table("summary.csv")
    original = original[original.fraction == 1.0]
    if len(original[original.rule == m.MAIN]) != 1:
        raise ValueError("Missing original")
    pairs = []
    rows = []
    summary = []
    family = t.family.to_numpy()
    w = weights(family, DRAWS)
    scores = [assigned(q, k, t.key) for k in r.RUNS]
    for name, y in zip(TARGETS, outcome, strict=True):
        accuracy = []
        hits = []
        seen = []
        samples = []
        for run, (score, picked, group) in zip(r.RUNS, scores, strict=True):
            i, _j, found, observed, result, draw = compare(
                group, family, y, score, picked, w
            )
            accuracy.append(result)
            hits.append(found)
            seen.append(observed)
            samples.append(draw)
            for k in range(s.SPLITS):
                keep = (group == k) & np.isfinite(y)
                pairs.append(
                    {
                        "target": name,
                        "run": run,
                        "fold": k,
                        "parents": keep.sum(),
                        "families": np.unique(family[keep]).size,
                        "flagged": y[keep].sum(),
                        "pairs": (group[i] == k).sum(),
                    }
                )
            for z, (arm, rule) in enumerate(KEYS):
                rows.append(
                    {
                        "target": name,
                        "run": run,
                        "arm": arm,
                        "rule": rule,
                        "parents": np.isfinite(y).sum(),
                        "flagged": np.nansum(y),
                        "pairs": len(i),
                        "right": result[z],
                        "found": found[z],
                        "observed": observed[z],
                        "skipped": np.isnan(draw[:, z]).sum(),
                    }
                )
        summary.extend(
            summarize(
                name,
                np.array(accuracy),
                np.array(hits),
                np.array(seen),
                np.array(samples),
            )
        )
    frame = pd.DataFrame(summary)
    s.save(ROOT / "coverage.csv", pd.DataFrame(pairs), check)
    s.save(ROOT / "partitions_scored.csv.gz", pd.DataFrame(rows), check)
    s.save(ROOT / "summary.csv", frame, check)
    return frame, np.stack([p for _, p, _ in scores]).sum(0)


def count(t, picked, check):
    rows = []
    for k, (arm, rule) in enumerate(KEYS):
        a = t[
            [
                "key",
                "name",
                "family",
                "flag",
                "mts0",
                "mts14",
                "alp",
                "screen_um",
                "exposure",
            ]
        ].copy()
        a["arm"] = arm
        a["rule"] = rule
        a["selections"] = picked[:, k]
        if a.selections.sum() != 20 * len(r.RUNS):
            raise ValueError("Repeated count")
        rows.append(a)
    s.save(ROOT / "frequency.csv.gz", pd.concat(rows, ignore_index=True), check)


def run(check=False):
    t, q = r.frozen()
    data, outcome = audit(t, TARGETS)
    frame, picked = records(t, outcome, q, check)
    count(data, picked, check)
    decision = decide(frame)
    decision["fits"] = s.stamp(ROOT / "lock.json")
    decision["original"] = s.stamp(s.OUT / "summary.csv")
    decision["readings"] = s.stamp(s.OUT / "alternate_calls.csv")
    s.save(ROOT / "decision.json", decision, check)
    print(json.dumps(decision, sort_keys=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
