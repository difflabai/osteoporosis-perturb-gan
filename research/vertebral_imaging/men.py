"""Score the male transfer after the individual priorities have been archived."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from capacity import slots_for_fraction, workload_comparison
from inputs import HERE, male_target, readings, save
from priorities import BASE, PRIMARY


def evaluate(cache, write):
    f = pd.read_csv(HERE / "men_priorities.csv")
    ids = male_target(cache).index
    assert ids.equals(pd.Index(f.loc[f.method == PRIMARY, "SEQN"]))
    d = readings(cache, ids)
    y = d.positive.to_numpy()
    severe = d.max_observed_grade.eq(3).to_numpy()
    rows = []
    for m in [*BASE, PRIMARY]:
        g = f[f.method == m].set_index("SEQN").loc[ids]
        for capacity in ("quarter", "half"):
            w = g[capacity].to_numpy()
            _, groups = np.unique(-g.score, return_inverse=True)
            rows.append(
                {
                    "method": m,
                    "capacity": capacity,
                    "n": len(ids),
                    "positive": y.sum(),
                    "severe": severe.sum(),
                    "unresolved": (~d.resolved).sum(),
                    "slots": w.sum(),
                    "found": w @ y,
                    "severe_found": w @ severe,
                    "unresolved_inside": w @ (~d.resolved),
                    "slots_for_80pct": slots_for_fraction(
                        groups, np.ones(len(ids), int), y
                    ),
                }
            )
    save(pd.DataFrame(rows), "men_yield.csv", write)
    save(workload_comparison(f, ids, y), "men_workload_uncertainty.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
