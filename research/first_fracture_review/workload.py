"""Describe how many review or scan slots would have reached four out of five known cases."""

import argparse
from pathlib import Path

import pandas as pd
from cohort import HERE, baseline, outcomes, table
from forecast import BASE, PRIMARY
from score import allocation


def workload(cache, write):
    pred = pd.read_csv(HERE / "forecasts.csv").set_index("source_row")
    data = baseline(cache)
    events = outcomes(cache, data.index).event
    rows = []
    for group, values in pred.groupby("group"):
        summarize(values, events.loc[values.index], BASE + [PRIMARY], str(group), rows)
    scans = pd.read_csv(HERE / "scan_forecasts.csv").set_index("SEQN")
    observed = (
        pd.read_csv(HERE / "scan_allocations.csv")
        .query("method=='older_age'")
        .set_index("SEQN")
    )
    assert scans.index.equals(observed.index)
    summarize(
        scans, observed.bmd.le(0.577), [*BASE, "ost", PRIMARY], "NHANES_DXA", rows
    )
    table(pd.DataFrame(rows), "workload.csv", write)


def summarize(pred, events, methods, cohort, rows):
    events = events.to_numpy(float)
    for method in methods:
        score = pred[method].to_numpy()
        low, high = 0, len(events)
        while high - low > 1:
            k = (low + high) // 2
            if allocation(score, k) @ events >= 0.8 * events.sum():
                high = k
            else:
                low = k
        selected = allocation(score, high)
        assert (
            selected @ events >= 0.8 * events.sum()
            and allocation(score, high - 1) @ events < 0.8 * events.sum()
        )
        rows.append(
            {
                "cohort": cohort,
                "method": method,
                "n": len(events),
                "known_cases": int(events.sum()),
                "slots_for_80pct_recorded": high,
                "captured": selected @ events,
            }
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    workload(a.cache, a.write)
