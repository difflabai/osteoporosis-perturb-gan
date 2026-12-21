"""Grade fixed bone-cell forecasts and compare matched five-slot lists."""

import argparse
from unittest.mock import patch

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import context_score as grade
    import formation_bridge_rank as br
    from formation_bridge_rank import F, publish, r
require_local(grade, br, r)
if grade.r is not r or grade.D != "osteo":
    raise ValueError("Wrong study")


def compare(table, main):
    primary = table[table.rule.eq(main)].set_index("key", verify_integrity=True)
    records = []
    for name, block in table.groupby("rule"):
        a = block.set_index("key", verify_integrity=True)
        if set(a.index) != set(primary.index) or not len(primary):
            raise ValueError("Changed comparison")
        a = a.loc[primary.index]
        x, y = primary["rank"], a["rank"]
        if any(set(z) != set(range(1, len(z) + 1)) for z in (x, y)):
            raise ValueError("Invalid order")
        # A selected, unresolved drug can increase the hit count of its own
        # list only if the other strategy did not select the same drug.
        picked = x <= 5
        other = y <= 5
        unknown = primary.slot.isna()
        delta = int(primary.slot[picked].sum() - a.slot[other].sum())
        records.append(
            {
                "main": main,
                "reference": name,
                "shared": int((picked & other).sum()),
                "extra": delta,
                "min_extra": delta - int((unknown & other & ~picked).sum()),
                "max_extra": delta + int((unknown & picked & ~other).sum()),
                "median_move": (x - y).abs().median(),
                "rho": primary.score.corr(a.score, method="spearman")
                if primary.score.nunique() > 1 and a.score.nunique() > 1
                else np.nan,
            }
        )
    return pd.DataFrame(records)


def run(check):
    forecast = br.frozen()
    labels = grade.observations()
    t = grade.attach(forecast, labels)
    metrics = []
    intervals = []
    decision = []
    overlaps = []
    for (pool, frac), group in t.groupby(["pool", "fraction"]):
        tab, ranked = r.evaluate.summary(group, pool, frac)
        metrics.append(tab)
        if frac != 1:
            continue
        near = pool in (r.NEAR, "strict near")
        main = br.MAIN if near else br.GEM["formation", "generated"]
        overlaps.append(compare(group, main).assign(pool=pool))
        if near:
            with patch.object(r, "MAIN", br.MAIN), patch.object(r, "COMPS", br.COMPS):
                h = grade.paired(tab, ranked, group)
                intervals.append(h.assign(pool=pool))
                decision.append({"pool": pool, **grade.decision(tab, h)})
    full = t[t.fraction.eq(1)]
    near = full[full.pool.eq(r.NEAR)]
    selected = labels[labels.key.isin(near.key)][["id", "outcome"]].sort_values("id")
    if len(selected) != r.COUNTS["osteo"][1]:
        raise ValueError("Wrong roster")
    publish(br.ROUND / "outcomes.csv", selected, check)
    for name, val in [
        ("results", pd.concat(metrics, ignore_index=True)),
        ("intervals", pd.concat(intervals, ignore_index=True)),
        ("choices", full[full["rank"] <= 10]),
        ("warnings", full[full.slot.eq(1)]),
        ("overlap", pd.concat(overlaps, ignore_index=True)),
        ("decision", pd.DataFrame(decision)),
    ]:
        publish(F / (name + ".csv"), val, check)
    print(decision)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    run(p.parse_args().check)
