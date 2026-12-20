"""Score locked training controls and diagnose which inputs can carry the association."""

import argparse
from dataclasses import replace

import numpy as np
import pandas as pd

import repeat_eval as prev
import text_fit as bt
from repeat_eval import ev
from text_fit import ROOT, fit, m, r, s

EXTRA = ["prefix length", "prefix ridge", "drug tokens", "simple ridge"]
KEYS = [
    *prev.KEYS,
    *((a, rule) for a in bt.ARMS for rule in bt.RULES),
    *(("single", k) for k in [*m.FEATURES, *EXTRA]),
]
PRIMARY = KEYS.index(prev.MAIN)
TEXT = ("prefix", "cheap", "reference")
FAMILY = "largest family removed"


def masks(t):
    sizes = t.groupby("family").size().sort_values(ascending=False)
    if sizes.iloc[0] <= sizes.iloc[1]:
        raise ValueError("No single largest family")
    return {
        "all": np.ones(len(t), bool),
        "with RNA": t.rna.to_numpy(bool),
        "without RNA": ~t.rna.to_numpy(bool),
        "with images": t.image.to_numpy(bool),
        "without images": ~t.image.to_numpy(bool),
        "with both": (t.rna & t.image).to_numpy(bool),
        "with neither": (~t.rna & ~t.image).to_numpy(bool),
        FAMILY: t.family.ne(sizes.index[0]).to_numpy(),
    }


def individual(study, d, prefix, t):
    out = np.full((len(t), len(m.FEATURES) + len(EXTRA)), np.nan)
    for k in range(s.SPLITS):
        tr, te = study.split(k, 1.0)
        y = fit.labels(t.key.iloc[tr])
        _, features = study.data(tr, y, te)
        for j, arm in enumerate(["prefix", "cheap"]):
            _, u = bt.features(study, tr, y, te, arm, d, prefix)
            np.testing.assert_array_equal(u[:, :8], features[:, :8])
            out[te, 16 + 2 * j : 18 + 2 * j] = u[:, 8:10]
        out[te, :16] = features
    if not np.isfinite(out).all() or np.abs(out).max() > 1 + 1e-12:
        raise ValueError("Invalid single input")
    return out


def prepare(t, q, z):
    data = s.table(ROOT / "controls.csv")
    if not t.key.equals(data.key):
        raise ValueError("Wrong inputs")
    d = data[bt.DESCRIPTORS].to_numpy(float)
    prefix = bt.prefix_features(data)
    study = fit.study(t)
    for run in r.RUNS:
        base, selected, group = prev.assigned(q, run, t.key)
        design = replace(study, group=group)
        design.validate()
        other = []
        for label in bt.ARMS:
            ax = z[z.run.eq(run) & z.arm.eq(label)].sort_values("key")
            if not t.key.equals(ax.key.reset_index(drop=True)) or not np.array_equal(
                ax.fold, group
            ):
                raise ValueError("Changed panel")
            other.append(ax[bt.RULES].to_numpy(float))
        x = individual(design, d, prefix, t)
        score = np.column_stack([base, *other, x])
        if score.shape != (len(t), len(KEYS)) or not np.isfinite(score).all():
            raise ValueError("Score shape")
        for label in [*r.ARMS, *bt.ARMS]:
            a, b = [KEYS.index((label, v)) for v in ("Average", "Negative average")]
            np.testing.assert_array_equal(score[:, a], -score[:, b])
        np.testing.assert_allclose(
            x[:, :16].mean(1),
            score[:, KEYS.index(("all", "Average"))],
            rtol=0,
            atol=1.0e-15,
        )
        pick = ev.top(pd.DataFrame({"fold": group}), score, m.N)
        np.testing.assert_array_equal(pick[:, : base.shape[1]], selected)
        if not np.all(pick.sum(0) == s.SPLITS * m.N):
            raise ValueError("Wrong selections")
        yield run, group, score, pick


def paired(group, family, y, keep, score, picked):
    ix = np.flatnonzero(keep)
    a, b = m.pairs(group[ix], family[ix], y[ix])
    i, j = ix[a], ix[b]
    credit = ev.orientation(score, i, j)
    backward = ev.orientation(-score, i, j)
    np.testing.assert_array_equal(credit + backward, np.ones_like(credit))
    found = (picked[keep] & y[keep, None].astype(bool)).sum(0)
    observed = picked[keep].sum(0)
    return i, j, found, observed, credit


def summarize(target, runs, w, family, y, keep):
    rows = []
    valid = []
    for run, group, score, pick in runs:
        i, j, found, observed, credit = paired(group, family, y, keep, score, pick)
        rate = credit.mean(0) if len(i) else np.full(len(KEYS), np.nan)
        if len(i):
            valid.append((rate, found, observed, i, j, credit))
        for k, (arm, rule) in enumerate(KEYS):
            rows.append(
                {
                    "target": target,
                    "run": run,
                    "arm": arm,
                    "rule": rule,
                    "parents": keep.sum(),
                    "families": np.unique(family[keep]).size,
                    "flagged": y[keep].sum(),
                    "pairs": len(i),
                    "right": rate[k],
                    "ties": (credit[:, k] == 0.5).sum(),
                    "reverse": 1 - rate[k],
                    "found": found[k],
                    "observed": observed[k],
                }
            )
    # A diagnostic subset can have zero pairs in an entire partition. Summarize the
    # eligible partitions separately and always preserve all twelve count rows.
    out = []
    missed = len(runs) - len(valid)
    if valid:
        x, f, o = [np.stack(col) for col in list(zip(*valid, strict=True))[:3]]
        draw = np.zeros((len(w), len(KEYS)))
        for _, _, _, i, j, credit in valid:
            draw += prev.bootstrap(w, i, j, credit)
        good = np.isfinite(draw).all(1)
        if good.any():
            boot = draw[good] / len(valid)
            lo, hi = np.quantile(boot, [0.025, 0.975], axis=0)
            g, h = np.quantile(boot[:, [PRIMARY]] - boot, [0.025, 0.975], axis=0)
    else:
        good = np.zeros(len(w), bool)
    for k, (arm, rule) in enumerate(KEYS):
        rec = {
            "target": target,
            "arm": arm,
            "rule": rule,
            "runs": len(valid),
            "empty_runs": missed,
            "parents": keep.sum(),
            "families": np.unique(family[keep]).size,
            "flagged": y[keep].sum(),
            "draws": good.sum(),
            "skipped": (~good).sum(),
        }
        if valid:
            gap = x[:, PRIMARY] - x[:, k]
            rec.update(
                mean=x[:, k].mean(),
                minimum=x[:, k].min(),
                maximum=x[:, k].max(),
                mean_found=f[:, k].mean(),
                choices=o[:, k].mean(),
                mean_gap=gap.mean(),
                all_wins=(gap > 0).sum(),
                all_ties=(gap == 0).sum(),
                all_more=(f[:, PRIMARY] > f[:, k]).sum(),
                all_equal=(f[:, PRIMARY] == f[:, k]).sum(),
            )
        if good.any():
            rec.update(low=lo[k], high=hi[k], gap_low=g[k], gap_high=h[k])
        out.append(rec)
    return rows, out


def decide(frame):
    a = frame[frame.target.eq("all")].set_index(["arm", "rule"], verify_integrity=True)
    old = s.table(r.ROOT / "summary.csv")
    old = old[old.target.eq("original")].set_index(
        ["arm", "rule"], verify_integrity=True
    )
    names = sorted((set(a) & set(old)) - {"target"})
    np.testing.assert_allclose(
        a.loc[old.index, names].to_numpy(float),
        old[names].to_numpy(float),
        rtol=0,
        atol=1.0e-13,
    )
    if not a.runs.eq(len(r.RUNS)).all() or not a.draws.gt(0).all():
        raise ValueError("Missing primary contrasts")
    v = a.loc[prev.MAIN]
    checks = {}
    for label in bt.ARMS:
        u = a.loc[(label, m.MAIN)]
        checks[label] = prev.decision(
            {
                "mean": v["mean"],
                "wins": u.all_wins,
                "gap_low": u.gap_low,
                "mean_found": v.mean_found,
                "main_other_found": u.mean_found,
            }
        )
    return {
        "passed": checks,
        "beats_drug_and_reference": all(checks[label] for label in TEXT),
        "fits": s.stamp(ROOT / "lock.json"),
        "prior": s.stamp(r.ROOT / "lock.json"),
        "outcome": s.stamp(s.OUT / "outcomes.csv"),
    }


def run(check):
    t, q, z = bt.frozen()
    outcome, vals = prev.audit(t, ["original"])
    family = outcome.family.to_numpy()
    w = prev.weights(family, prev.DRAWS)
    runs = list(prepare(t, q, z))
    rows = []
    summary = []
    for label, keep in masks(outcome).items():
        a, b = summarize(label, runs, w, family, vals[0], keep)
        rows.extend(a)
        summary.extend(b)
    frame = pd.DataFrame(summary)
    answer = decide(frame)
    s.save(ROOT / "partitions_scored.csv.gz", pd.DataFrame(rows), check)
    s.save(ROOT / "summary.csv", frame, check)
    s.save(ROOT / "decision.json", answer, check)
    print(len(rows), "scores", answer["passed"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
