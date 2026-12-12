"""Fixed-vector comparisons in external biopsy studies. No fitting on these outcomes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammaln

from datasets_geo import CENT, ENRICH, EPISODES, EST, series, verify
from reference import FORMATION, HERE, PRIMARY, RESORPTION, SIMPLE, SINGLE, save

DRAWS = 5000


def draw_indices(labels, repeats=DRAWS, seed=119):
    if not np.array_equal(np.unique(labels), [0, 1]):
        raise ValueError("Expected two comparison groups")
    rng = np.random.default_rng(seed)
    return [
        rng.choice(i, size=(repeats, len(i)), replace=True)
        for i in (np.flatnonzero(labels == v) for v in (0, 1))
    ]


def projection(x, model):
    shared = model.index.intersection(x.columns, sort=False)
    if not model.index.is_unique or not x.columns.is_unique or len(shared) < 5000:
        raise ValueError("Check symbol mapping")
    v = model.loc[shared].to_numpy(float)
    norm = np.linalg.norm(v, axis=0)
    if min(norm) <= 0 or not np.isfinite(v).all():
        raise ValueError("Invalid direction")
    scores = x[shared].to_numpy(float) @ (v / norm)
    return pd.DataFrame(scores, columns=model.columns), len(shared)


def panels(x, models):
    result = {}
    available = []
    for name, genes in [("resorption", RESORPTION), ("formation", FORMATION)]:
        common = [k for k in genes if k in x]
        if len(common) < 2:
            raise ValueError("Marker set missing")
        available.append(
            {
                "score": name,
                "present": len(common),
                "missing": " ".join(k for k in genes if k not in x),
            }
        )
        result[name] = x[common].mean(axis=1)
        for k in common:
            result[name + " without " + k] = x[[a for a in common if a != k]].mean(
                axis=1
            )
    for k in SINGLE:
        available.append(
            {"score": k, "present": int(k in x), "missing": k if k not in x else ""}
        )
        if k in x:
            result[k] = x[k]
    marker = pd.DataFrame(result)
    out = []
    for tag, skip in [("all", []), ("outside", RESORPTION + FORMATION)]:
        predicted, n = projection(x, models.drop(index=skip, errors="ignore"))
        available.append({"score": tag, "present": n, "missing": ""})
        frame = predicted.join(marker) if tag == "all" else predicted
        out.append((tag, frame))
    return out, pd.DataFrame(available)


def stats(ref, active):
    """Inputs are resamples by people. The first dimension can be one."""
    diff = active.mean(1) - ref.mean(1)
    n, m = ref.shape[1], active.shape[1]
    df = n + m - 2
    dev = np.sqrt(
        ((n - 1) * ref.var(axis=1, ddof=1) + (m - 1) * active.var(axis=1, ddof=1)) / df
    )
    adj = np.exp(gammaln(df / 2) - 0.5 * np.log(df / 2) - gammaln((df - 1) / 2))
    g = np.divide(adj * diff, dev, out=np.full_like(diff, np.nan), where=dev > 0)
    gap = active[:, :, None] - ref[:, None, :]
    lower = ((gap < 0) + 0.5 * (gap == 0)).mean((1, 2))
    return np.column_stack([diff, g, lower])


def compare(frame, y, indices):
    c, t = indices
    if not ((y[c] == 0).all() and (y[t] == 1).all() and len(y) == len(frame)):
        raise ValueError("Crossover")
    rows = []
    prob = {}
    boot = {}
    for key in frame:
        x = frame[key].to_numpy(float)
        if not np.isfinite(x).all():
            raise ValueError("Missing values")
        actual = stats(x[None, y == 0], x[None, y == 1])[0]
        values = stats(x[c], x[t])
        prob[key] = actual[-1]
        boot[key] = values[:, -1]
        r = {
            "score": key,
            "control_n": int((y == 0).sum()),
            "active_n": int((y == 1).sum()),
            "control_mean": x[y == 0].mean(),
            "active_mean": x[y == 1].mean(),
        }
        for k, name in enumerate(["difference", "hedges_g", "lower_rate"]):
            draws = values[:, k]
            draws = draws[np.isfinite(draws)]
            a, b = (
                np.quantile(draws, [0.025, 0.975]) if len(draws) else (np.nan, np.nan)
            )
            r.update(
                {
                    name: actual[k],
                    name + "_low": a,
                    name + "_high": b,
                    name + "_draws": len(draws),
                }
            )
        rows.append(r)
    adv = []
    for key in SIMPLE:
        if key in prob:
            gap = prob[PRIMARY] - prob[key]
            lo, hi = np.quantile(boot[PRIMARY] - boot[key], [0.025, 0.975])
            adv.append(
                {
                    "baseline": key,
                    "gain": gap,
                    "low": lo,
                    "high": hi,
                    "cleared": bool(gap >= 0.05 and lo > 0),
                }
            )
    return pd.DataFrame(rows), pd.DataFrame(adv)


def evaluate(folder, k, write):
    weights = pd.read_csv(
        HERE / "vectors.csv.gz",
        index_col="gene",
        float_precision="round_trip",
        keep_default_na=False,
    )
    matrix, group = series(folder, k)
    label = EPISODES[k]
    comparisons = [("treatment", 1)]
    if k == EST:
        comparisons.append(("young vs older", 2))
    detail = []
    gain = []
    for name, j in comparisons:
        keep = group != 3 - j
        y = (group[keep] == j).astype(int)
        indices = draw_indices(y)
        x = matrix.iloc[keep].reset_index(drop=True)
        panels0, coverage = panels(x, weights)
        for tag, frame in panels0:
            stats0, pair = compare(frame, y, indices)
            detail.append(stats0.assign(scope=tag, contrast=name))
            gain.append(pair.assign(scope=tag, contrast=name))
    out = pd.concat(detail, ignore_index=True)
    vs = pd.concat(gain, ignore_index=True)
    save(label + ".csv", out, write)
    save(label + "_advantages.csv", vs, write)
    save(label + "_coverage.csv", coverage, write)
    result = out[(out.scope == "all") & (out.contrast == "treatment")].set_index(
        "score"
    )
    check = vs[(vs.scope == "all") & (vs.contrast == "treatment")]
    controls = result.loc[["resorption", "formation", PRIMARY]]
    print(
        k,
        controls[
            [
                "difference",
                "hedges_g",
                "lower_rate",
                "lower_rate_low",
                "lower_rate_high",
            ]
        ]
        .round(4)
        .to_string(),
    )
    print(check.round(5).to_string(index=False))
    if set(check.baseline) != set(SIMPLE):
        raise ValueError("Incomplete primary comparison")
    return {
        "series": k,
        "lower_bound_above_chance": bool(controls.loc[PRIMARY, "lower_rate_low"] > 0.5),
        "beats_baselines": bool(check.cleared.all()),
        "resorption_lower": bool(controls.loc["resorption", "difference"] < 0),
        "formation_expected": bool(
            (1 if k == EST else -1) * controls.loc["formation", "difference"] > 0
        ),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--estradiol", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    verify(a.folder)
    labs = [EST] if a.estradiol else [CENT, ENRICH]
    rows = [evaluate(a.folder, l, a.write) for l in labs]
    table = pd.DataFrame(rows)
    save(
        ("estradiol" if a.estradiol else "denosumab") + "_decision.csv", table, a.write
    )
