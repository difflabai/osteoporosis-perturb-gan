"""Test whether the donor marker also ranks dish mineralization at a second site."""

import argparse
from pathlib import Path

import pandas as pd
from cohort import HERE, source, table
from score import evaluate


def run(cache, stage, write):
    path = source(cache, "SurfaceMarker_MSC.txt")
    features = pd.read_csv(
        path, sep="\t", usecols=["ID", "Sample_site", "Media", "ITGA11_MFI"]
    )
    available = (
        pd.read_csv(path, sep="\t", usecols=["AZR_Quantification"]).notna().iloc[:, 0]
    )
    assert features.ID.is_unique and len(features) == 14 and available.sum() == 6
    candidates = (
        features.loc[available]
        .sort_values(["ITGA11_MFI", "ID"], ascending=[False, True])
        .copy()
    )
    assert candidates.Media.eq("HPL").all() and candidates.ITGA11_MFI.notna().all()
    candidates["rank"] = range(1, len(candidates) + 1)
    table("stanford_ranks.csv", candidates, write if stage == "freeze" else False)
    if stage == "score":
        locked = pd.read_csv(HERE / "stanford_ranks.csv")
        labels = pd.read_csv(path, sep="\t", usecols=["ID", "AZR_Quantification"])
        data = locked.merge(labels, on="ID", validate="one_to_one")
        table("stanford_outcomes.csv", data, write)
        data.index = data.ID.astype(str)
        result = evaluate(data.ITGA11_MFI, data.AZR_Quantification, 3)
        table("stanford_performance.csv", pd.DataFrame([result]), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["freeze", "score"])
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.cache, args.stage, args.write)
