"""Participant-level comparisons within each held country. No pooled accuracy claim."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

from inference import read
from predict import GROUP, MAIN, SOURCE, WEIGHTED, estimate, outer, priors, subsamples
from source import SEED, load, save

B = 10000
REFS = ["clinical", "prevalence", MAIN, "only_FDPS", "genes"]


def draws(y):
    rng = np.random.default_rng(SEED)
    # Sample women within the two observed outcome strata, preserving denominators.
    n = int(y.sum())
    m = len(y) - n
    assert min(n, m) > 0 and set(y) == {0, 1}
    return rng.multinomial(n, np.ones(n) / n, size=B) / n, rng.multinomial(
        m, np.ones(m) / m, size=B
    ) / m


def pair_auc(y, p, a, b):
    pos = p[y == 1]
    neg = p[y == 0]
    diff = pos[:, None] - neg[None, :]
    concordance = (diff > 0) + 0.5 * (diff == 0)
    point = concordance.mean()
    np.testing.assert_allclose(point, roc_auc_score(y, p), atol=1e-12)
    distribution = np.einsum("ij,ij->i", a @ concordance, b)
    return point, distribution, int((diff > 0).sum()), int((diff == 0).sum())


def limits(x):
    return tuple(np.quantile(x, [0.025, 0.975]))


def aligned(df):
    data = df.pivot(index="row", columns="method", values="prediction").sort_index()
    z = df.groupby("row").truth
    assert (z.nunique() == 1).all() and not data.isna().any().any()
    return data, z.first().reindex(data.index).to_numpy()


def binary(df):
    x, y = aligned(df)
    a, b = draws(y)
    metrics = {}
    scores = []
    differences = []
    for name in x:
        p = x[name].to_numpy()
        assert np.all((p >= 0) & (p <= 1))
        point, dist, correct, ties = pair_auc(y, p, a, b)
        sq = (p - y) ** 2
        brier = (a @ sq[y == 1]) * y.mean() + (b @ sq[y == 0]) * (1 - y.mean())
        metrics[name] = (point, dist, sq.mean(), brier)
        lo, hi = limits(dist)
        scores.append(
            {
                "method": name,
                "n": len(y),
                "cases": int(y.sum()),
                "observed": y.mean(),
                "estimated": p.mean(),
                "gap": p.mean() - y.mean(),
                "pairs": a.shape[1] * b.shape[1],
                "ordered": correct,
                "tied": ties,
                "auc": point,
                "auc_low": lo,
                "auc_high": hi,
                "brier": sq.mean(),
            }
        )
    for name, (auc, dist, mse, bs) in metrics.items():
        for ref in REFS:
            if ref not in metrics or name == ref:
                continue
            xref, r, s, t = metrics[ref]
            l, h = limits(dist - r)
            low, high = limits(t - bs)
            differences.append(
                {
                    "method": name,
                    "reference": ref,
                    "n": len(y),
                    "delta_auc": auc - xref,
                    "auc_low": l,
                    "auc_high": h,
                    "brier_reduction": s - mse,
                    "brier_low": low,
                    "brier_high": high,
                }
            )
    return scores, differences


def regression(df):
    x, y = aligned(df)
    ix = np.random.default_rng(SEED).integers(len(y), size=(B, len(y)))
    rows = []
    for name in x:
        p = x[name].to_numpy()
        sq = (p - y) ** 2
        err = (x["clinical"].to_numpy() - y) ** 2
        slope, intercept = (
            np.polyfit(p, y, 1) if np.ptp(p) > 1e-10 else (np.nan, np.nan)
        )
        l, h = limits(1 - sq[ix].mean(1) / err[ix].mean(1))
        rows.append(
            {
                "method": name,
                "n": len(y),
                "mean": y.mean(),
                "predicted": p.mean(),
                "bias": (p - y).mean(),
                "mse": sq.mean(),
                "rmse": np.sqrt(sq.mean()),
                "median_ae": np.median(np.abs(p - y)),
                "rho": spearmanr(y, p).statistic if np.ptp(p) > 1e-10 else np.nan,
                "cal_slope": slope,
                "cal_intercept": intercept,
                "gain_vs_clinical": 1 - sq.mean() / err.mean(),
                "low": l,
                "high": h,
            }
        )
    return rows


def learning(d):
    w = priors()
    for design, site, _, a, b in outer(d):
        if design != "external":
            continue
        y = d.GROUP.to_numpy()[b]
        for rep, frac, train in [*subsamples(d, a), (0, 1.0, a)]:
            for name in ["clinical", MAIN, "genes"]:
                p, _ = estimate(d, GROUP, name, train, b, w)
                yield {
                    "destination": site,
                    "fraction": frac,
                    "repeat": rep,
                    "training": len(train),
                    "method": name,
                    "auc": roc_auc_score(y, p),
                    "brier": np.square(p - y).mean(),
                }


def correlations(d):
    for country, g in d.groupby("NATION"):
        for y, baseline in [("lumbar", "BMDL1"), ("femoral", "BMDF1")]:
            s = g.dropna(subset=[y, baseline])
            base = s[baseline].to_numpy()
            delta = s[y].to_numpy()
            fdps = s.FDPS.to_numpy() == 2
            gg_change = delta[fdps].mean() if fdps.any() else np.nan
            yield {
                "country": country,
                "site": y,
                "n": len(s),
                "baseline_change_rho": spearmanr(base, delta).statistic,
                "months_change_rho": spearmanr(s.PERIOD, delta).statistic,
                "n_gg": fdps.sum(),
                "gg_change": gg_change,
                "others_change": delta[~fdps].mean(),
                "diff": gg_change - delta[~fdps].mean(),
            }


def decision(summary, diff, cont):
    z = summary.query("design=='external'").set_index(["method", "destination"])
    u = diff.query("design=='external' and reference=='clinical'").set_index(
        ["method", "destination"]
    )
    c = cont.query("design=='external' and target=='lumbar'").set_index(
        ["method", "destination"]
    )
    for site in SOURCE:
        a = z.loc[MAIN, site]
        b = u.loc[MAIN, site]
        criteria = {
            "auc_070": a.auc >= 0.7,
            "advantage_over_005": b.delta_auc > 0.05,
            "positive_lower_bound": b.auc_low > 0,
            "brier_better_clinical": a.brier < z.loc[("clinical", site), "brier"],
            "brier_better_prevalence": a.brier < z.loc[("prevalence", site), "brier"],
            "spine_mse_better": c.loc[(MAIN, site), "mse"]
            < c.loc[("clinical", site), "mse"],
        }
        for key, ok in criteria.items():
            yield (MAIN, site, key, ok)
        for name in WEIGHTED:
            t = z.loc[name, site]
            yield (name, site, "beats_unweighted_auc", t.auc > a.auc)
            yield (name, site, "beats_unweighted_brier", t.brier < a.brier)


def evaluate(folder, write):
    data = load(folder)
    result = read(folder)
    scores, diff, cont = [], [], []
    for (design, site, target), block in result.groupby(
        ["design", "destination", "target"]
    ):
        key = {"design": design, "destination": site, "target": target}
        if target == GROUP:
            s, v = binary(block)
            scores.extend([{**key, **r} for r in s])
            diff.extend([{**key, **r} for r in v])
        else:
            cont.extend([{**key, **r} for r in regression(block)])
    s, d, c = map(pd.DataFrame, (scores, diff, cont))
    verdict = pd.DataFrame(
        decision(s, d, c), columns=["model", "destination", "criterion", "met"]
    )
    curves = pd.DataFrame(learning(data))
    save("classification.csv", s, write)
    save("paired.csv", d, write)
    save("continuous.csv", c, write)
    save("learning.csv", curves, write)
    save("associations.csv", pd.DataFrame(correlations(data)), write)
    save("decision.csv", verdict, write)
    z = s[
        (s.design == "external")
        & s.method.isin(["genes", MAIN, "clinical", "only_FDPS", "prevalence"])
    ]
    print(
        z[["destination", "method", "n", "auc", "auc_low", "auc_high", "brier", "gap"]]
        .round(4)
        .to_string(index=False)
    )
    print(verdict[verdict.model.eq(MAIN) & ~verdict.met].to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
