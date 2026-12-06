"""Construct historical replication pairs independently of the target program."""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def history():
    folder = ROOT.parent / "trial_replication"
    earlier = pd.read_csv(folder / "anchors.csv").set_index("drug")
    later = pd.read_csv(folder / "confirmations.csv")
    # The 2018 trial postdates the 2016 FRAME source.
    later = later.loc[later.trial.ne("Reid 2018")]
    return [
        (
            r.drug,
            earlier.loc[r.drug, "trial"],
            r.trial,
            earlier.loc[r.drug, "effect"],
            earlier.loc[r.drug, "se"],
            r.effect,
        )
        for r in later.itertuples()
    ]


def main():
    df = pd.DataFrame(
        history(),
        columns=["drug", "first", "next", "first_effect", "first_se", "next_effect"],
    )
    if (
        (df["first"] == df["next"]).any()
        or df.first_se.le(0).any()
        or df.duplicated(["drug", "first", "next"]).any()
    ):
        raise ValueError("Invalid trial pair or standard error")
    df["x"] = df.first_effect / df.first_se
    df["y"] = df.next_effect / df.first_se
    if not np.isfinite(df[["x", "y"]]).all().all():
        raise ValueError("Nonfinite trial contrast")
    df.to_csv(
        ROOT / "history.csv", index=False, float_format="%.12g", lineterminator="\n"
    )


if __name__ == "__main__":
    main()
