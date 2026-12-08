"""Evaluate the frozen US scan order against the independently collected DXA values."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, table
from forecast import BASE, PRIMARY
from score import allocation, coverage
from survey import module, participants


def score(cache, write):
    pred = pd.read_csv(HERE / "scan_forecasts.csv").set_index("SEQN")
    people = participants(cache)
    assert pred.index.equals(people.index)
    meas = module(cache, "DXXFEM_J").reindex(pred.index)
    bmd = meas.DXXNKBMD.where(meas.DXAFMRST.eq(1))
    assert bmd.dropna().between(0.1, 2.0).all()
    rows = []
    choices = []
    for scope, grp in [("all", pred), ("under_80", pred.loc[people.Age.lt(80)])]:
        vals = bmd.loc[grp.index]
        for method in [*BASE, "ost", PRIMARY]:
            rank = grp[method].to_numpy()
            for fraction in (0.1, 0.25, 0.5, 1.0):
                k = int(fraction * len(grp))
                sel = allocation(rank, k)
                assert np.isclose(sel.sum(), k)
                for threshold in (0.577, 0.558):
                    result = coverage(sel, vals.le(threshold), vals.notna())
                    rows.append(
                        dict(
                            scope=scope,
                            method=method,
                            participants=len(grp),
                            valid=vals.notna().sum(),
                            threshold=threshold,
                            slots=k,
                            **result,
                        )
                    )
                if scope == "all" and fraction == 0.25:
                    choices.extend(
                        {
                            "SEQN": i,
                            "method": method,
                            "prob": p,
                            "valid": pd.notna(v),
                            "bmd": v,
                        }
                        for i, p, v in zip(grp.index, sel, vals)
                    )
    table(pd.DataFrame(rows), "scan_scores.csv", write)
    table(pd.DataFrame(choices), "scan_allocations.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    score(a.cache, a.write)
