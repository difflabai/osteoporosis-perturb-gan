"""Count measured PTH strata among the prior fracture model's held Tokyo patients."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, baseline, source, table

sys.path.insert(0, str(HERE.parent))
from dialysis_fracture import data as tokyo


def crosswalk(cache, tokyo_cache, write):
    frame = tokyo.landmark(tokyo.records(tokyo_cache, "held"))
    flags = pd.read_csv(tokyo.HERE / "forecasts.csv").query("method=='primary_3000'")[
        ["person", "flag"]
    ]
    labs = pd.read_excel(
        tokyo.source(tokyo_cache), usecols=["ID", "iPTH", "PTX"]
    ).rename(columns={"ID": "id", "iPTH": "pth", "PTX": "prior_ptx"})
    frame = frame.merge(flags, on="person", how="left", validate="one_to_one").merge(
        labs, on="id", how="left", validate="one_to_one"
    )
    assert (
        len(frame) == 90
        and frame[["flag", "pth", "age", "prior_ptx"]].notna().all().all()
    )
    b = baseline(source(cache))
    assert np.isfinite(b.age).all() and frame.prior_ptx.isin([0, 1]).all()
    rows = []
    for label, g in [
        ("all", frame),
        ("flagged", frame.loc[frame.flag.eq(1)]),
        ("unflagged", frame.loc[frame.flag.eq(0)]),
    ]:
        for treatment, v in [
            ("any", g),
            ("started", g.loc[g.treated.eq(1)]),
            ("deferred", g.loc[g.treated.eq(0)]),
        ]:
            rows.append(
                [
                    label,
                    treatment,
                    len(v),
                    v.pth.lt(103.8).sum(),
                    v.pth.lt(130).sum(),
                    v.pth.between(130, 600).sum(),
                    v.pth.gt(600).sum(),
                    v.age.median(),
                    v.age.gt(b.age.max()).sum(),
                    v.prior_ptx.sum(),
                    v.pth.min(),
                    v.pth.median(),
                    v.pth.max(),
                ]
            )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "fracture_model",
                "treatment",
                "n",
                "pth_lt103_8",
                "pth_lt130",
                "pth_130_to_600",
                "pth_gt600",
                "median_age",
                "older_than_biopsy_max",
                "prior_ptx",
                "min_pth",
                "median_pth",
                "max_pth",
            ],
        ),
        "tokyo.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("tokyo_cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    crosswalk(args.cache, args.tokyo_cache, args.write)
