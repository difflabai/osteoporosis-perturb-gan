"""Do the fixed formation profiles recognize opposite marker directions after drug exposure?"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_profiles as pred
    from formation_profiles import HERE, P, f, publish, read, stamp
require_local(pred)
LAB = HERE.parent / "tissue_check"
BIO = HERE.parent / "biopsy"
with local_imports():
    sys.path[:0] = [str(BIO), str(LAB)]
    import datasets_geo as biopsy
    import extract_study as tissue
if Path(tissue.__file__).parent != LAB or Path(biopsy.__file__).parent != BIO:
    raise ValueError("Wrong study source")
PLAN = "373381c9159488574e6b211401549d85952e11d9"
OUT = P / "biopsy"
CONTROLS = ("direct", "projected", "markers")
GENES = [*tissue.FORMATION, "PTH1R", "FDPS"]
FILES = ["individual.csv", "metrics.csv", "paired.csv", "symbols.csv"]
ORDER = ["centrifuged", "enriched", "estradiol"]


def projection(x, v):
    norm = np.linalg.norm(v)
    if norm == 0 or not np.isfinite(norm):
        raise ValueError("Invalid profile")
    return x @ (v / norm)


def models():
    h, g = pred.frozen()
    z = read(P / "profile_map.csv.gz")
    if not np.array_equal(z.target, g):
        raise ValueError("Changed gene map")
    use = z.gene.ne("") & ~z.gene.duplicated(keep=False)
    frame = pd.DataFrame(
        dict(**pred.average(h), swapped=pred.average(h, "null")["generated"])
    )
    return frame.loc[use].set_axis(z.gene[use])


def projections(frame, m):
    common = m.index.intersection(frame.columns, sort=False)
    if len(common) < 10000 or not frame.columns.is_unique or not common.is_unique:
        raise ValueError("Changed input panel")
    matrix = frame.loc[:, common].to_numpy(float)
    coverage = {}
    for gene in GENES:
        coverage[gene] = {
            "profile": gene in m.index,
            "measured": gene in frame,
            "included": gene in common,
        }
    panel = [v for v in tissue.FORMATION if v in frame]
    if not panel or "PTH1R" not in frame:
        raise ValueError("Inspect absent controls")
    values = {
        "markers": frame[panel].mean(axis=1).to_numpy(),
        "PTH1R": frame.PTH1R.to_numpy(),
    }
    for method in m:
        values[method] = projection(matrix, m.loc[common, method].to_numpy())
    for key in [*GENES, "all"]:
        drop = GENES if key == "all" else [key]
        keep = ~common.isin(drop)
        values["drop_" + key] = projection(
            matrix[:, keep], m.loc[common[keep], "generated"].to_numpy()
        )
    y = pd.DataFrame(values)
    if not np.isfinite(y.to_numpy()).all():
        raise ValueError("Invalid score")
    return y, coverage, len(common)


def patterns(y):
    rng = np.random.default_rng(f.SEED)
    n0, n1 = np.bincount(y)
    wh = [np.flatnonzero(y == i) for i in (0, 1)]
    weights = []
    for n in (n0, n1):
        picked = rng.integers(0, n, (5000, n))
        w = np.zeros((5000, n), dtype=int)
        np.add.at(w, (np.arange(5000)[:, None], picked), 1)
        weights.append(w / n)
    ix = np.random.default_rng(f.SEED + 1).permuted(
        np.broadcast_to(y, (10000, n0 + n1)), axis=1
    )
    if (ix.sum(axis=1) != n1).any():
        raise ValueError("Broken label shuffle")
    return wh, weights, ix.astype(float)


def compare(x, direction, draws):
    (i0, i1), (w0, w1), perm = draws
    a, b = x[i1], x[i0]
    d = direction * (a[:, None] - b[None, :])
    wins = (d > 0) + 0.5 * (d == 0)
    rate = wins.mean()
    boot = ((w1 @ wins) * w0).sum(axis=1)
    diff = a.mean() - b.mean()
    unscaled = w1 @ a - w0 @ b
    lo, hi = np.quantile(boot, [0.025, 0.975])
    ll, hh = np.quantile(unscaled, [0.025, 0.975])
    k = len(a)
    n = len(b)
    leave = min(
        (wins.sum() - wins.sum(axis=0)).min() / (k * (n - 1)),
        (wins.sum() - wins.sum(axis=1)).min() / ((k - 1) * n),
    )
    # Mid-ranks yield the same pair fraction for every relabeling, including exact ties.
    ranks = pd.Series(x * direction).rank(method="average").to_numpy()
    observed = (ranks[i1].sum() - k * (k + 1) / 2) / (n * k)
    if not np.isclose(rate, observed, atol=1e-14, rtol=0):
        raise ValueError("Ordering conflict")
    shuffled = (perm @ ranks - k * (k + 1) / 2) / (n * k)
    p = (1 + int((np.abs(shuffled - 0.5) >= abs(rate - 0.5) - 1e-13).sum())) / (
        1 + len(perm)
    )
    values = {
        "treated": k,
        "control": n,
        "pairs": k * n,
        "matches": wins.sum(),
        "ties": int((d == 0).sum()),
        "fraction": rate,
        "low": lo,
        "high": hi,
        "omit_min": leave,
        "p": p,
        "difference": diff,
        "mean_low": ll,
        "mean_high": hh,
        "mean_favorable": bool(diff * direction > 0),
    }
    return values, boot


def evaluate(folder):
    model = models()
    scores = []
    paired = []
    individual = []
    symbols = []
    for label, key, drug, design, scale, frame, y, info in tissue.datasets(folder):
        sign = 1 if label == "estradiol" else -1
        if np.bincount(y).tolist() != ([19, 20] if sign == 1 else [15, 15]):
            raise ValueError("Wrong subjects")
        tab, cover, genes = projections(frame, model)
        draws = patterns(y)
        names = biopsy.labels(folder, key)
        ids = names.index[names < 2]
        np.testing.assert_array_equal(names.loc[ids].to_numpy(), y)
        scope = {
            "series": key,
            "comparison": label,
            "scale": scale,
            "drug": drug,
            "expected": "higher" if sign == 1 else "lower",
            "shared": genes,
        }
        for gene, entry in cover.items():
            symbols.append(dict(**scope, gene=gene, **entry))
        individual.append(tab.assign(**scope, sample=ids, treated=y))
        boot = {}
        frac = {}
        for method in tab:
            data, dist = compare(tab[method].to_numpy(), sign, draws)
            scores.append(dict(**scope, method=method, **data))
            boot[method] = dist
            frac[method] = data["fraction"]
        for method in [*CONTROLS, "PTH1R", "swapped"]:
            low, high = np.quantile(boot["generated"] - boot[method], [0.025, 0.975])
            paired.append(
                dict(
                    **scope,
                    control=method,
                    gain=frac["generated"] - frac[method],
                    low=low,
                    high=high,
                )
            )
    return (
        pd.concat(individual, ignore_index=True),
        pd.DataFrame(scores),
        pd.DataFrame(paired),
        pd.DataFrame(symbols),
    )


def decision(t, c):
    combined = True
    verdict = {}
    for label in ORDER:
        a = t[t.comparison.eq(label)]
        m = a[(a.scale == "original") & (a.method == "generated")].iloc[0]
        b = c[
            c.comparison.eq(label) & c.scale.eq("original") & c.control.isin(CONTROLS)
        ]
        if len(a) != 34 or len(b) != 3:
            raise ValueError("Missing bone test")
        extra = a[a.method.eq("generated") | a.method.str.startswith("drop_")]
        holds = bool(
            extra.fraction.gt(0.5).all()
            and extra.mean_favorable.all()
            and extra.omit_min.gt(0.5).all()
        )
        base = bool(m.fraction > 0.5 and m.mean_favorable)
        passes = bool(holds and m.low > 0.5 and (b.low > 0).all())
        verdict[label] = {
            "direction": base,
            "robust": holds,
            "meets_primary_rule": passes,
        }
        combined &= base if label == "enriched" else passes
    return {"replace_markers": combined, "checks": verdict}


def receipt():
    files = [
        HERE / k
        for k in [
            "FORMATION_HUMAN_PLAN.md",
            "formation_human.py",
            "formation/lock.json",
        ]
    ]
    files.extend(
        [
            BIO / "datasets_geo.py",
            BIO / "sources.csv",
            LAB / "extract_study.py",
            *[OUT / k for k in FILES],
        ]
    )
    return {str(x.relative_to(HERE.parent)): stamp(x) for x in files}


def run(folder, check):
    data = evaluate(folder)
    for name, t in zip(FILES, data, strict=True):
        publish(OUT / name, t, check)
    v = decision(data[1], data[2])
    publish(OUT / "decision.json", dict(plan=PLAN, archive=receipt(), **v), check)
    print(v)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    if a.folder:
        run(a.folder, a.check)
    elif a.check:
        if receipt() != json.loads((OUT / "decision.json").read_text())["archive"]:
            raise ValueError("Changed biopsy record")
    else:
        p.error("Use the biopsy folder or --check")
