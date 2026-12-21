"""Post hoc bound on any third follow-up result at the recorded forecasts."""

import argparse
import json
import math

import numpy as np
import pandas as pd

from hip_evaluate import MAIN, P, publish, read, receipt

FILE = P / "attainable.csv"
BASE = "hip_change"


def bounds(base_total, other_total, base_prediction, other_prediction):
    """Sharp bounds on relative error reduction, over every positive odds ratio."""
    vals = (base_total, other_total, base_prediction, other_prediction)
    if not np.isfinite(vals).all() or min(vals) <= 0:
        raise ValueError("Require positive errors and forecasts")
    # On the log scale, F(x)=1-(B+|b-x|)/(A+|a-x|) is monotone
    # or constant between the two breakpoints. At either infinity F tends to 0.
    gap = abs(math.log(base_prediction) - math.log(other_prediction))
    return {
        "distance": gap,
        "min_difference": (other_total - base_total - gap) / 3,
        "max_difference": (other_total - base_total + gap) / 3,
        "lower": min(0, 1 - (other_total + gap) / base_total),
        "upper": max(0, 1 - other_total / (base_total + gap)),
    }


def audit():
    if json.loads((P / "evaluation.json").read_text()) != receipt():
        raise ValueError("Clinical replay required")
    forecasts = read(P / "external.csv.gz").set_index("trial", verify_integrity=True)
    forecasts["odds_ratio"] = pd.to_numeric(
        forecasts.odds_ratio.replace("", np.nan), errors="raise"
    )
    usable = forecasts[~forecasts.repeat]
    new = usable[usable.odds_ratio.notna()]
    pending = usable[usable.odds_ratio.isna()]
    if set(new.index) != {"McCloskey-2004", "Watts-1990"} or list(pending.index) != [
        "Reginster-2001"
    ]:
        raise ValueError("Check the set of new drugs")

    def total(m):
        return abs(np.log(new[m] / new.odds_ratio)).sum()

    missing = pending.iloc[0]
    follow = read(P / "sensitivity.csv.gz")
    records = []
    for m in follow.loc[follow.scope.eq("new"), "model"]:
        r = bounds(total(BASE), total(m), missing[BASE], missing[m])
        records.append(
            dict(
                model=m,
                base_total=total(BASE),
                other_total=total(m),
                base_prediction=missing[BASE],
                other_prediction=missing[m],
                **r,
            )
        )
    result = pd.DataFrame(records)
    if len(result[result.model.eq(MAIN)]) != 1 or result.model.duplicated().any():
        raise ValueError("Wrong model inventory")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    results = audit()
    publish(FILE, results, parser.parse_args().check)
    print(results[results.model.eq(MAIN)].to_string(index=False))
