"""Separate missing markers from dilution across thousands of genes after seeing the miss."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_human as h
    from formation_human import HERE, P, publish, read, stamp
require_local(h)
OUT = P / "coverage"
PLAN = "e408dc56e1f93757a3da36dfd6dfde702d752091"
SHARED = ["COL1A1", "SPARC", "SPP1", "BGLAP", "ALPL", "GJA1"]
CHECKS = ["eight", "broad", "six", "direct", "projected"]
FILES = ["metrics.csv", "paired.csv", "weights.csv"]


def check_shared(model):
    markers = h.tissue.FORMATION
    if [g for g in markers if g in model.index] != SHARED or set(markers) - set(
        SHARED
    ) != {"SP7", "IBSP"}:
        raise ValueError("Panel changed")
    return markers


def focused(frame, model, omit):
    genes = [g for g in SHARED if g != omit]
    values = frame[genes].to_numpy()
    weights = model.loc[genes]
    out = {"six": values.mean(axis=1)}
    for method in model:
        out[method] = h.projection(values, weights[method].to_numpy())
    return out


def evaluate(folder):
    model = h.models()
    markers = check_shared(model)
    original = read(h.OUT / "individual.csv")
    scores = []
    paired = []
    for label, series, drug, design, scale, frame, y, info in h.tissue.datasets(folder):
        t = original[(original.series == series) & (original.scale == scale)]
        if not set(markers) <= set(frame.columns):
            raise ValueError("Missing reference markers")
        names = h.biopsy.labels(folder, series)
        np.testing.assert_array_equal(t["sample"], names.index[names < 2])
        np.testing.assert_array_equal(t.treated, y)
        tab, _, _ = h.projections(frame, model)
        np.testing.assert_array_equal(
            tab[["markers", "generated"]], t[["markers", "generated"]]
        )
        sign = 1 if label == "estradiol" else -1
        draws = h.patterns(y)
        base = {"comparison": label, "drug": drug, "scale": scale}
        dist = {}
        rate = {}
        for omit in ["none", *SHARED]:
            vals = focused(frame, model, omit)
            if omit == "none":
                vals.update(
                    eight=tab.markers.to_numpy(), broad=tab.generated.to_numpy()
                )
            for method, a in vals.items():
                stats, boot = h.compare(a, sign, draws)
                scores.append(dict(**base, omit=omit, method=method, **stats))
                if omit == "none":
                    dist[method] = boot
                    rate[method] = stats["fraction"]
        for method in ["six", *model]:
            for ctrl in CHECKS:
                if method == ctrl:
                    continue
                low, high = np.quantile(dist[method] - dist[ctrl], [0.025, 0.975])
                paired.append(
                    dict(
                        **base,
                        method=method,
                        control=ctrl,
                        gain=rate[method] - rate[ctrl],
                        low=low,
                        high=high,
                    )
                )
    return pd.DataFrame(scores), pd.DataFrame(paired), model.loc[SHARED].reset_index()


def decision(scores, paired):
    main = paired[
        (paired.scale == "original")
        & (paired.method == "six")
        & (paired.control == "broad")
    ].set_index("comparison", verify_integrity=True)
    if set(main.index) != set(h.ORDER):
        raise ValueError("Missing comparison")
    gap = main.at["centrifuged", "low"] > 0 and main.at["enriched", "gain"] > 0
    prim = ["centrifuged", "estradiol"]
    s = scores[scores.method == "generated"]
    t = s[(s.omit == "none") & (s.scale == "original") & s.comparison.isin(prim)]
    b = paired[
        paired.comparison.isin(prim)
        & (paired.scale == "original")
        & (paired.method == "generated")
        & ~paired.control.eq("broad")
    ]
    if len(s) != 42 or len(t) != 2 or len(b) != 8:
        raise ValueError("Incomplete tests")
    preferred = (
        (s.omit_min > 0.5).all()
        and (s.fraction > 0.5).all()
        and s.mean_favorable.all()
        and (t.low > 0.5).all()
        and (b.low > 0).all()
    )
    return {"gap_with_same_genes": bool(gap), "prefer_generated": bool(preferred)}


def receipt():
    files = [
        h.OUT / "decision.json",
        HERE / "FORMATION_COVERAGE_PLAN.md",
        HERE / "formation_coverage.py",
        *[OUT / k for k in FILES],
    ]
    return {str(x.relative_to(HERE)): stamp(x) for x in files}


def run(folder, check):
    if h.receipt() != json.loads((h.OUT / "decision.json").read_text())["archive"]:
        raise ValueError("Check biopsy experiment")
    if folder:
        data = evaluate(folder)
        for k, t in zip(FILES, data, strict=True):
            publish(OUT / k, t, check)
    elif check:
        data = [read(OUT / k) for k in FILES]
    else:
        raise ValueError("Supply the public biopsy directory")
    result = decision(*data[:2])
    publish(OUT / "decision.json", dict(plan=PLAN, archive=receipt(), **result), check)
    print(result)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path, nargs="?")
    p.add_argument("--check", action="store_true")
    run(**vars(p.parse_args()))
