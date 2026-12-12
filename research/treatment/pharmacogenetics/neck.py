"""Exploratory discrimination within spine groups and exact bounds with missing neck outcomes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score

from evaluate import draws, limits, pair_auc
from inference import read
from source import load, save


def bounds(y, s):
    """Rank-sum extrema over all binary assignments of the unobserved labels, including ties."""
    ranks = rankdata(s)
    missing = np.sort(ranks[np.isnan(y)])
    selected = ranks[y == 1]
    k = np.arange(len(missing) + 1)
    positives = k + len(selected)
    assert positives.min() > 0 and positives.max() < len(y)
    pairs = positives * (len(y) - positives)
    offset = selected.sum() - positives * (positives + 1) / 2
    low = (offset + np.r_[0, np.cumsum(missing)]) / pairs
    high = (offset + np.r_[0, np.cumsum(missing[::-1])]) / pairs
    return low.min(), high.max()


def check(data, score):
    neck = np.where(data.femoral.isna(), np.nan, (data.femoral < 0).astype(float))
    spine = data.GROUP.to_numpy()
    low, high = bounds(neck, score)
    observed = np.isfinite(neck)
    wins = total = 0
    for name, ix in [
        ("all", observed),
        ("spine_loss", observed & (spine == 1)),
        ("spine_gain", observed & (spine == 0)),
    ]:
        y = neck[ix]
        p = score[ix]
        r = {
            "stratum": name,
            "observed": len(y),
            "losses": int(y.sum()),
            "missing_neck": np.sum(~observed)
            if name == "all"
            else np.sum(~observed & (spine == int(name == "spine_loss"))),
        }
        if len(np.unique(y)) == 2:
            m, dist, correct, tied = pair_auc(y, p, *draws(y))
            count = int(y.sum() * (len(y) - y.sum()))
            l, h = limits(dist)
            r.update(auc=m, pairs=count, low=l, high=h)
            if name != "all":
                wins += correct + tied * 0.5
                total += count
            else:
                r.update(
                    lumbar_label_auc=roc_auc_score(y, spine[ix]), worst=low, best=high
                )
        yield r
    yield {
        "stratum": "same_spine_pairs",
        "auc": wins / total if total else np.nan,
        "pairs": total,
    }


def main(folder, write):
    d = load(folder)
    f = read(folder).query("design=='external' and target=='GROUP' and method=='genes'")
    rows = []
    for site, z in f.groupby("destination"):
        sample = d.loc[z.row]
        np.testing.assert_array_equal(sample.GROUP, z.truth)
        rows.extend(
            {"destination": site, **r} for r in check(sample, z.prediction.to_numpy())
        )
    frame = pd.DataFrame(rows)
    save("spine_strata.csv", frame, write)
    print(frame.round(3).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    main(a.folder, a.write)
