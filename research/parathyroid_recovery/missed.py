"""Explore whether recorded skeletal history retrieves cases below the lower PTH cutoff."""

import argparse
from pathlib import Path

import pandas as pd
from cohort import baseline, outcomes, source, table

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    path = source(args.cache)
    frame = outcomes(path, baseline(path))
    measured = frame.dropna(subset=["pth"])
    low = measured.loc[measured.pth.le(45)]
    rows = []
    for name, mask in [
        ("fractures", low.fractures.eq(1)),
        ("osteoporosis", low.osteoporosis.eq(1)),
        ("osteitis", low.osteitisfibrosa.eq(1)),
        (
            "any_skeletal_history",
            low[["fractures", "osteoporosis", "osteitisfibrosa"]].any(axis=1),
        ),
    ]:
        rows.append(
            {
                "added_flag": name,
                "low_pth_n": len(low),
                "low_pth_cases": low.hbs.sum(),
                "extra_reviews": mask.sum(),
                "extra_cases": low.loc[mask, "hbs"].sum(),
                "cases_still_missed": low.loc[~mask, "hbs"].sum(),
            }
        )
    table(pd.DataFrame(rows), "missed_cases.csv", args.write)
