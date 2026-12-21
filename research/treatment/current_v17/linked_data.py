"""Recover the 14 placebo comparisons and the two known imaging gaps in SABRE."""

import argparse
import sys
from pathlib import Path

import numpy as np

from iteration_scope import local_imports, require_local

with local_imports():
    import linked_fit as run
    from linked_fit import HERE, OUT, publish, stamp
require_local(run)
FRACTURES = HERE.parent / "fractures"
with local_imports():
    sys.path.insert(0, str(FRACTURES))
    import trials as original

if Path(original.__file__).resolve() != FRACTURES / "trials.py":
    raise ValueError("Wrong SABRE data")


def build(folder, check):
    d, markers = original.development(folder)
    original.save("markers", markers, False)
    data = d[d.endpoint.eq("vertebral")].copy()
    if (
        len(data) != 14
        or data.drug.nunique() != 11
        or set(original.KEYS) - set(data.drug) != set()
    ):
        raise ValueError("Coverage changed")
    data["x"] = data.bmd
    data["y"] = -np.log(data.ratio)
    data["key"] = data.drug
    other = d.drop_duplicates("trial")[["trial", "drug", "group", "bmd"]]
    reviewed = other.merge(
        data[["trial", "ratio", "table", "err"]],
        how="left",
        on="trial",
        validate="one_to_one",
    )
    if len(reviewed) != 16 or set(reviewed[reviewed.ratio.isna()].trial) != {
        "ALN-III",
        "HORIZON-RFT",
    }:
        raise ValueError("Unexpected end points")
    reviewed["source"] = np.where(
        reviewed.ratio.isna(),
        "missing",
        np.where(reviewed.table.eq(True), "Table 1", "Figure 1"),
    )
    publish(
        OUT / "pairs.csv",
        data[["trial", "key", "drug", "x", "y", "ratio", "group"]],
        check,
    )
    publish(OUT / "review.csv", reviewed, check)
    publish(
        OUT / "input.json",
        {
            "source": "https://doi.org/10.1002/jbmr.4433",
            "xml": stamp(folder / original.ORIG),
            "image": stamp(folder / original.IMAGE),
            "code": stamp(FRACTURES / "trials.py"),
            "markers": stamp(FRACTURES / "markers.csv"),
        },
        check,
    )
    run.panel()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    build(args.folder, args.check)
