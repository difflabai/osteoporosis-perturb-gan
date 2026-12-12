"""Describe training-size sensitivity without revising the frozen picks."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from evaluate import measured, outcomes
from rank import SIZES, features, save
from records import HERE, registry, training


def learning(file):
    meta = registry(file)
    queries = pd.read_csv(HERE / "scores.csv")
    entries = pd.read_csv(HERE / "registry.csv")
    rows = []
    by_date = meta.loc[meta.split.eq("training"), "document_year"].dropna().unique()
    for year in sorted(by_date):
        current = meta[meta.document_year.le(year)]
        tr = training(file, current)
        if tr.anchor.sum() == 0:
            continue
        for split in ("dose", "library"):
            q = queries[queries.split.eq(split)]
            truth = measured(outcomes(file, entries, split), split)
            assert set(q.key).isdisjoint(tr.key)
            x = features(tr, q).merge(truth, on="key", validate="one_to_one")
            for rule in ("ridge", "neighbor"):
                order = x.sort_values([rule, "key"], ascending=[False, True])
                exact = order.effect_for_rank.dropna()
                rho = spearmanr(-np.arange(len(exact)), exact).statistic
                rows.append(
                    {
                        "through": int(year),
                        "training": len(tr),
                        "anchors": int(tr.anchor.sum()),
                        "split": split,
                        "rule": rule,
                        "exact": len(exact),
                        "spearman": rho,
                        "k": SIZES[split],
                        "hits": int(order.head(SIZES[split]).endpoint.eq("hit").sum()),
                    }
                )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    df = learning(a.file)
    print(df.query("rule=='ridge' and split=='dose'").round(3).to_string(index=False))
    save({"learning": df}, a.write)
