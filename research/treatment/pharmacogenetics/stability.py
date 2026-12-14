"""Post hoc checks, including refitting under two-country participant resampling."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit, logit
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

from inference import read
from predict import CS, GROUP, Scale, apply, estimate, outer, priors, train_model
from source import GENES, SEED, load, save

BOOT = 500


def sample(rng, y, idx):
    return np.sort(
        np.concatenate(
            [
                rng.choice(idx[y[idx] == k], size=(y[idx] == k).sum(), replace=True)
                for k in (0, 1)
            ]
        )
    )


def held_groups(train, y):
    """All copies of a training person stay together in each internal split."""
    ids = np.unique(train)
    assert min(np.bincount(y[ids])) >= 4
    for a, b in StratifiedKFold(4, shuffle=True, random_state=SEED).split(ids, y[ids]):
        first = train[np.isin(train, ids[a])]
        second = train[np.isin(train, ids[b])]
        assert (
            len(first) + len(second) == len(train)
            and not np.intersect1d(first, second).size
        )
        yield first, second


def refit(x, y, train, test):
    assert not np.intersect1d(train, test).size
    options = CS
    sse = np.zeros(len(options))

    def arrays(a, b):
        t = Scale.fit(x[a], range(x.shape[1]), {})
        return t.transform(x[a]), t.transform(x[b])

    for a, b in held_groups(train, y):
        u, v = arrays(a, b)
        for i, c in enumerate(options):
            p = apply(train_model(u, y[a], "genes", True, c), v, True)
            sse[i] += np.sum(np.square(p - y[b]))
    c = options[np.flatnonzero(sse <= sse.min() + 1e-10)[0]]
    u, v = arrays(train, test)
    p = apply(train_model(u, y[train], "genes", True, c), v, True)
    return p


def bootstrap(d):
    rng = np.random.default_rng(SEED)
    y = d.GROUP.to_numpy(dtype=int)
    x = d[GENES].to_numpy()
    single = d[["FDPS"]].to_numpy()
    for design, country, _, tr, te in outer(d):
        if design != "external":
            continue
        for k in range(BOOT):
            a = sample(rng, y, tr)
            b = sample(rng, y, te)
            p = refit(x, y, a, te)
            s = refit(single, y, a, te)
            for label, idx in [
                ("source", np.arange(len(te))),
                ("both", np.searchsorted(te, b)),
            ]:
                z = y[te[idx]]
                auc = roc_auc_score(z, p[idx])
                fdps = roc_auc_score(z, s[idx])
                yield (
                    country,
                    label,
                    k,
                    auc,
                    fdps,
                    auc - fdps,
                    np.square(z - p[idx]).mean(),
                )
            if (k + 1) % 100 == 0:
                print(country, k + 1, flush=True)


def summaries(b):
    for (site, what), g in b.groupby(["destination", "vary"]):
        for metric in ["auc", "fdps", "gain", "brier"]:
            x = g[metric]
            low, high = x.quantile([0.025, 0.975])
            yield {
                "destination": site,
                "vary": what,
                "metric": metric,
                "repeats": len(g),
                "median": x.median(),
                "low": low,
                "high": high,
            }


def variants(d):
    w = priors()
    for design, site, _, tr, te in [*outer(d), *outer(d, True)]:
        if design == "mixed":
            continue
        y = d.GROUP.to_numpy()
        for omit in [None, *GENES]:
            if design != "external" and omit:
                continue
            names = [n for n in GENES if n != omit]
            x = d[names].to_numpy()
            p = refit(x, y, tr, te)
            if omit is None:
                reference, _ = estimate(d, GROUP, "genes", tr, te, w)
                np.testing.assert_allclose(reference, p, rtol=1e-10)
                reverse = d.copy()
                reverse["GGPS1"] = 2 - reverse.GGPS1
                inv, _ = estimate(reverse, GROUP, "genes", tr, te, w)
                np.testing.assert_allclose(p, inv, atol=1e-8)
            yield {
                "design": design,
                "destination": site,
                "omit": omit or "none",
                "n": len(te),
                "auc": roc_auc_score(y[te], p),
                "brier": np.mean(np.square(y[te] - p)),
                "prevalence": y[te].mean(),
                "mean_score": p.mean(),
            }


def transport(d, f):
    a = f[(f.design == "external") & f.target.eq("GROUP") & f.method.eq("genes")]
    assert a.row.nunique() == len(a) == len(d)
    rows = []
    for country, df in a.groupby("destination"):
        v = d.loc[df.row].copy()
        assert (v.NATION == country).all()
        np.testing.assert_array_equal(v.GROUP, df.truth)
        p = df.prediction.to_numpy()
        v["score"] = p
        for outcome, include, col in [
            ("lumbar_paired_neck", v.femoral.notna(), "lumbar"),
            ("femoral_any_loss", v.femoral.notna(), "femoral"),
            ("femoral_excluding_ties", v.femoral.abs() > 0, "femoral"),
            ("femoral_gt_3_1", v.femoral.abs() > 3.1, "femoral"),
            ("lumbar_missing_neck", v.femoral.isna(), "lumbar"),
        ]:
            q = v[include]
            case = q[col] < 0
            if case.nunique() < 2:
                auc = np.nan
            else:
                auc = roc_auc_score(case, q.score)
            rows.append(
                {
                    "destination": country,
                    "outcome": outcome,
                    "n": len(q),
                    "lumbar_loss": q.GROUP.sum(),
                    "loss": case.sum(),
                    "ties": q[col].eq(0).sum(),
                    "auc": auc,
                    "same_sign_as_lumbar": ((q.lumbar * q[col]) > 0).sum(),
                }
            )
    return pd.DataFrame(rows)


def prevalence(d, f):
    a = f[(f.design == "external") & f.target.eq("GROUP") & f.method.eq("genes")]
    for site, df in a.groupby("destination"):
        prior = d.loc[d.NATION != site, "GROUP"].mean()
        p = df.prediction.to_numpy()
        y = df.truth.to_numpy()
        assert all((p > 0) & (p < 1))
        for fraction, title in [
            (0.10, "10pct"),
            (0.25, "25pct"),
            (0.50, "50pct"),
            (0.75, "75pct"),
            (prior, "source"),
            (y.mean(), "actual"),
        ]:
            weights = np.where(
                y == 1, fraction / y.mean(), (1 - fraction) / (1 - y.mean())
            )
            for shift in [False, True]:
                z = expit(logit(p) + logit(fraction) - logit(prior)) if shift else p
                est = np.average(z, weights=weights)
                yield {
                    "destination": site,
                    "mixture": title,
                    "loss_fraction": fraction,
                    "oracle": shift,
                    "mean_prediction": est,
                    "gap": est - fraction,
                    "brier": np.average((z - y) ** 2, weights=weights),
                }


def run(folder, write):
    d = load(folder)
    f = read(folder)
    save("ablation.csv", pd.DataFrame(variants(d)), write)
    save("second_site.csv", transport(d, f), write)
    save("mixture.csv", pd.DataFrame(prevalence(d, f)), write)
    b = pd.DataFrame(
        bootstrap(d),
        columns=["destination", "vary", "repeat", "auc", "fdps", "gain", "brier"],
    )
    save("refits.csv", b, write)
    check = pd.DataFrame(summaries(b))
    save("refit_limits.csv", check, write)
    print(check[check.vary == "both"].round(3).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    run(a.folder, a.write)
