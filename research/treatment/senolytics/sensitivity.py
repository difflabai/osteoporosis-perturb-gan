"""Exploratory checks of figure discrepancies found after opening the trial."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from trial import ARMS, check, holm, load, main, overlap, read, verify


def remainder(overall, upper, tol):
    distance = abs(overall[:, None] - upper)
    i, j = linear_sum_assignment(distance)
    assert len(i) == len(upper) and distance[i, j].max() <= tol
    return np.delete(overall, i)


def alternate(pct):
    # If pct = 100*(followup-baseline)/baseline, this replaces the denominator
    # with followup. Agreement does not establish which inputs were used.
    return pct / (1 + pct / 100)


def diagnose(data, write):
    rows = []
    observed = []
    for assay in ("5", "1+5"):
        scenarios = []
        for name, letter, week in [
            ("CTx", "b", 2),
            ("P1NP", "e", 2),
            ("Radius", "a", 20),
        ]:
            if assay == "1+5" and name != "CTx":
                continue
            full, h, l = read(data, name, week, letter, assay)
            meta = {"variant": assay, "readout": name, "week": week}
            for arm, x, upper, lower in zip(ARMS, full, h, l, strict=True):
                pooled = np.concatenate([upper, lower])
                diagnostic = {
                    **meta,
                    "arm": arm,
                    "expected": len(x),
                    "grouped": len(pooled),
                    "exact": overlap(x, pooled, 0.0),
                    "within_0_0005": overlap(x, pooled, 0.000500001),
                    "within_0_005": overlap(x, pooled, 0.005),
                    "alternate_denominator_0_005": overlap(x, alternate(pooled), 0.005),
                }
                if name == "CTx":
                    diagnostic["max_error_alternate"] = np.max(
                        abs(np.sort(x) - np.sort(alternate(pooled)))
                    )
                    assert diagnostic["max_error_alternate"] < 0.0001
                else:
                    residue = remainder(x, upper, 0.005)
                    diagnostic["upper_exact"] = overlap(x, upper, 0.0)
                    diagnostic["upper_total"] = len(upper)
                    diagnostic["lower_match_0_005"] = overlap(residue, lower, 0.005)
                    diagnostic["lower_total"] = len(lower)
                rows.append(diagnostic)
            if name == "CTx":
                a, b = [tuple(alternate(z) for z in v) for v in [h, l]]
                scenario = "alternate denominator in both groups"
            else:
                a, b = (
                    h,
                    tuple(
                        remainder(x, upper, 0.005)
                        for x, upper in zip(full, h, strict=True)
                    ),
                )
                scenario = "use remainder of overall panel for lower group"
            scenarios.append({**meta, "scenario": scenario, **check(a, b)})
        observed.extend(scenarios)
    verify(pd.DataFrame(rows), "diagnostics", write)
    tab = pd.DataFrame(observed)
    # Consider just one changed outcome in each sensitivity. Retain the original
    # comparison family and the original p values for all unmodified endpoints.
    source = pd.read_csv(
        Path(__file__).with_name("interaction.csv"), dtype={"variant": str}
    )
    for i, row in tab.iterrows():
        sample = source[source.variant == row.variant].reset_index(drop=True)
        idx = sample.index[
            sample.readout.eq(row.readout) & sample.week.eq(row.week)
        ].item()
        sample.loc[idx, "p"] = row.p
        tab.loc[i, "holm_this_change_only"] = holm(sample.p)[idx]
    verify(tab, "sensitivity", write)
    print(
        tab[
            [
                "readout",
                "estimate",
                "lo",
                "hi",
                "holm_this_change_only",
                "gain_over_common",
                "gain_over_zero",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.source)
    diagnose(load(args.source), args.write)
