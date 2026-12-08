"""Compare the locked donor selections with observed histology and mineralization."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, design, outcomes, source, table
from scipy.stats import spearmanr


def ranks(values):
    return values.sort_index().sort_values(ascending=False, kind="stable").index


def evaluate(scores, histology, count):
    truth = histology.loc[scores.index]
    selected = ranks(scores)[:count]
    best = ranks(truth)[:count]
    chosen_mean = truth.loc[selected].mean()
    all_means = np.array([np.mean(values) for values in combinations(truth, count)])
    return {
        "n": len(scores),
        "budget": count,
        "selected": "|".join(selected),
        "hits": len(set(selected) & set(best)),
        "selected_mean": chosen_mean,
        "oracle_mean": truth.loc[best].mean(),
        "regret": truth.loc[best].mean() - chosen_mean,
        "random_mean": truth.mean(),
        "random_as_good": (all_means >= chosen_mean - 1e-12).sum() / len(all_means),
        "rho": spearmanr(scores, truth).statistic,
    }


def score(cache, write):
    early = pd.read_csv(HERE / "early_scores.csv")
    late = pd.read_csv(HERE / "day14_ranks.csv")
    histology = outcomes(cache, 1, "Quant_Implant").set_index("Donor").Quant_Implant
    assert len(histology) == 8 and histology.notna().all() and histology.index.is_unique
    measured = (
        design(cache)
        .query("Implant == 1")
        .set_index("Donor")
        .join(late.set_index("Donor").score.rename("AZR"), validate="one_to_one")
        .join(histology, validate="one_to_one")
        .sort_index()
    )
    table("held_measurements.csv", measured.reset_index(), write)
    azr_errors = []
    for method, group in early.groupby("method"):
        if method in {"direct_ALP", "ITGA11"}:
            continue
        preds = group.set_index("Donor").score
        observed = measured.loc[preds.index, "AZR"]
        azr_errors.append(
            {
                "method": method,
                "n": len(preds),
                "mae": (preds - observed).abs().mean(),
                "rho": spearmanr(preds, observed).statistic
                if preds.nunique() > 1
                else np.nan,
            }
        )
    table("azr_errors.csv", pd.DataFrame(azr_errors), write)
    scores = pd.concat([early, late[early.columns]], ignore_index=True)
    common = measured.index[measured.ITGA11.eq(1) & measured.MFI_ITGA11.notna()]
    assert len(common) == 7
    accuracy, sensitivity = [], []
    for group_name, ids in [("all", histology.index), ("marker_measured", common)]:
        for method, group in scores.groupby("method"):
            preds = group.set_index("Donor").score.reindex(ids)
            if preds.isna().any() or method == "training_mean":
                continue
            for k in (2, 3, 4):
                accuracy.append(
                    {
                        "panel": group_name,
                        "method": method,
                        **evaluate(preds, histology, k),
                    }
                )
            for donor in sorted(ids):
                sensitivity.append(
                    {
                        "panel": group_name,
                        "method": method,
                        "omitted": donor,
                        **evaluate(preds.drop(donor), histology, 3),
                    }
                )
    table("implant_performance.csv", pd.DataFrame(accuracy), write)
    table("omit_one.csv", pd.DataFrame(sensitivity), write)

    data = pd.read_csv(source(cache, "Sorting_MSC.txt"), sep="\t").query(
        "assay == 'AZR'"
    )
    paired = []
    for marker in ("ITGA11", "CD73", "CD151"):
        pairs = data.pivot(
            index="Replicate", columns="condition", values=marker
        ).dropna()
        assert len(pairs) == 4 and (pairs.low > 0).all()
        pairs["high_over_low"] = pairs.high / pairs.low
        paired.append(pairs.assign(marker=marker).reset_index())
    table("paired_mineralization.csv", pd.concat(paired), write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    score(args.cache, args.write)
