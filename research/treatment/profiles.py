"""Use the two mature-cell profiles underlying the original osteoclast panel."""

import argparse
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import cohorts

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    cohorts.DATA = parser.parse_args().data
    early, labels = cohorts.osteoclast()
    other, groups = cohorts.external_osteoclast()
    day9 = early.loc[labels.day.eq(9)]
    mature = other.loc[groups["cell type"].eq("OC-like cells")]
    assert len(day9) == 8 and len(mature) == 8
    profiles = pd.concat(
        [day9.mean(), mature.mean()], axis=1, keys=["day9", "oc_like"], join="inner"
    )
    profiles.to_csv(
        HERE / "profiles.csv.gz",
        index_label="gene",
        float_format="%.10g",
        compression={"method": "gzip", "mtime": 0},
    )
