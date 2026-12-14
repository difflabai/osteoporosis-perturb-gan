"""Reuse the locked forecasts and assays to compare separate fits on three bone tasks."""

import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from contrast import alternative
from diagnose import HERE, report, weights

GIP = HERE.parent / "gip"
FUNCTION = HERE.parent / "ffar4"
sys.path[:0] = [str(GIP), str(FUNCTION)]
from estimate import learn, supervised, uncalibrated
from evaluate import alignment, pairs, retrieve
from freeze import data, receipt, record, source


def combine(folder, label, df, field="reference"):
    """Compare with the first analysis and confirm identical control results."""
    before = pd.read_csv(folder / (label + ".csv"))
    after = df.reset_index(drop=True)
    for frame in (before, after):
        assert frame[field].eq("v17").any()
    cols = [k for k in df.columns if k != "holm"]
    for d in (after, before):
        assert set(d.columns) == set(df.columns)
    check = [
        d.loc[d[field].ne("v17"), cols].reset_index(drop=True) for d in (after, before)
    ]
    pd.testing.assert_frame_equal(*check, check_dtype=False, rtol=1e-6, atol=1e-7)
    # Repeated, exploratory outcomes. Avoid a second multiplicity correction
    # that drops the original v17 arm from the comparison family.
    alt = after.loc[after[field].eq("v17"), cols].copy()
    alt[field] = "separate"
    return pd.concat([before[cols], alt], ignore_index=True)


def treatment(folder, bone, dirs):
    c, t, _, x, meta, _, _ = pairs(folder, bone)
    ranks, recovered = retrieve(t - c, x, meta, dirs)
    result = {}
    for label, df in [
        ("maturation", alignment(t - c, x, meta, dirs)),
        ("ranks", ranks),
        ("class", recovered),
    ]:
        result["independent_gip_" + label] = combine(GIP, label, df)
    # Also apply the original full-gene denominator used in the standalone
    # 100 nM panel. Rank order can change with the set of genes.
    bis = HERE.parent / "bisphosphonate"
    panel = pd.read_csv(bis / "predicted.csv.gz", index_col="gene")
    original = pd.read_csv(bis / "projections.csv").set_index("name")
    assert list(panel) == list(original.index)
    v = -weights(dirs)["v17"].reindex(panel.index, fill_value=0).to_numpy()
    z = panel.to_numpy()
    scores = (z.T @ v) / (np.linalg.norm(z, axis=0) * np.linalg.norm(v))
    out = original[["class_member", "empirical", "v17"]].assign(separate=scores)
    for method in ("empirical", "v17", "separate"):
        out[method + "_rank"] = out[method].rank(ascending=False)
    result["independent_bisphosphonate"] = out.reset_index()
    return result


def erosion(folder, bone, dirs):
    x, z = data(folder, bone)
    record("forecast", receipt(z), False)
    src = source(folder, "OC_activity.txt").set_index("Donor")
    a = src.loc[["Donor" + str(n) for n in x.index]]
    y = a.Resorption.to_numpy(float)
    for fold, items in z.items():
        ref = weights(dirs, fold)["v17"]
        items["v17"] = x[ref.index].values @ ref.values
        items["TRAP"] = a.TRAP_d9.to_numpy(float)
    perm = np.array(list(itertools.permutations(y)))
    assert perm.shape == (40320, 8)
    return {
        "independent_erosion_" + label: combine(FUNCTION, label, df, "predictor")
        for label, df in [
            ("uncalibrated", uncalibrated(z, y, perm)),
            ("prediction", supervised(z, y, perm)),
            ("curves", learn(z, y)),
        ]
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("gip", type=Path)
    ap.add_argument("function", type=Path)
    ap.add_argument("bone", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    dirs = alternative(HERE).reset_index()
    results = treatment(args.gip, args.bone, dirs)
    results.update(erosion(args.function, args.bone, dirs))
    report(results, args.write)
    for k, d in results.items():
        if "reference" in d:
            print(
                k, d[d.reference.eq("separate")].head(5).round(4).to_string(index=False)
            )
        elif "predictor" in d:
            print(k, d[d.predictor.eq("separate")].round(4).to_string(index=False))
        else:
            print(k, d.nsmallest(5, "separate_rank").name.tolist())
