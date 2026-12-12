"""Evaluate the frozen clinical and molecular forecasts in the two separate follow-up tables."""

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

from forecast import paired, weights
from trials import HERE, ORIG, REVIEW, cell, held, rows, save

IDENTITY = ["sample", "trial", "drug", "endpoint"]
FIELDS = ["bmd", "comparison", "train_drugs", "extrapolated", "layer"]


def number(value):
    # Accept a printed point with optional interval. Do not replace missing effects by ties.
    v = value.replace("−", "-").strip()
    if v in ("", "-", "—", "–", "NA", "NR", "N/A"):
        return np.nan
    m = re.fullmatch(r"(\d*\.\d+|\d+)(?:\s*[\(\[].+[\]\)])?[a-z*†‡]*", v)
    if not m or not (float(m.group(1)) > 0):
        raise ValueError("Review numeric effect " + repr(v))
    return float(m.group(1))


def read_effects(source):
    base = held(source)
    details = []
    for sample, filename, order, start in [
        ("other", ORIG, ["all", "vertebral", "hip", "nonvertebral"], 4),
        ("update", REVIEW, ["vertebral", "all"], 5),
    ]:
        idx = base[base["sample"] == sample]
        for item, tr in zip(idx.itertuples(), rows(source, filename, 3), strict=True):
            assert len(tr) == start + len(order)
            for j, k in enumerate(order):
                details.append(
                    {
                        "sample": sample,
                        "trial": item.trial,
                        "drug": item.drug,
                        "endpoint": k,
                        "group": item.group,
                        "reported": cell(tr[start + j]),
                        "ratio": number(cell(tr[start + j])),
                    }
                )
    tab = pd.DataFrame(details)
    assert not tab.duplicated(IDENTITY).any() and len(tab) == 46
    return tab


def mode_columns(table):
    return [c for c in table if c not in IDENTITY + FIELDS]


def combine(archive, truth):
    assert not archive.duplicated(IDENTITY).any()
    assert not truth.duplicated(IDENTITY).any()
    r = archive.merge(truth, on=IDENTITY, validate="1:1", how="left")
    if len(r) != len(archive) or r.group.isna().any():
        raise ValueError("Wrong comparison or endpoint")
    r["comparison_kind"] = np.where(
        r["group"].eq("sequence"),
        "sequence",
        np.where(r.comparison == "PBO", "placebo", "active"),
    )
    return r


def subsets(table, mode):
    trial = table[table["sample"].eq("other")]
    if mode == "clinical":
        pbo = trial[trial.comparison_kind.eq("placebo")]
        yield "placebo", pbo
        yield "without_fluoride", pbo[pbo.drug.ne("sodium fluoride")]
        for kind in ("active", "sequence"):
            if trial.comparison_kind.eq(kind).any():
                yield kind, trial[trial.comparison_kind == kind]
        extra = table[table["sample"].eq("update")]
        if len(extra):
            yield "updated_sequence", extra
    else:
        assert trial.comparison_kind.eq("placebo").all() and len(trial) == len(table)
        yield "bisphosphonates", trial
        yield "new_drugs", trial[trial.drug.ne("zoledronic acid")]


def measures(t, columns):
    y = t[t.ratio.notna()].reset_index(drop=True)
    if y.empty:
        return pd.DataFrame(
            [
                {"model": k, "comparisons": 0, "drugs": 0, "eligible": len(t)}
                for k in columns
            ]
        )
    w = weights(y)
    w = w / w.sum()
    a = np.log(y.ratio.to_numpy())
    p = np.log(y[columns].to_numpy())
    dif = p - a[:, None]
    i, j = np.triu_indices(len(y), 1)
    ok = (y.drug.values[i] != y.drug.values[j]) & (np.abs(a[i] - a[j]) > 1e-12)
    i, j = i[ok], j[ok]
    order = np.sign(a[i] - a[j])[:, None] * np.sign(np.round(p[i] - p[j], 8))
    concordance = (
        np.average(0.5 + 0.5 * order, axis=0, weights=w[i] * w[j])
        if len(i)
        else np.full(len(columns), np.nan)
    )
    return pd.DataFrame(
        {
            "model": columns,
            "eligible": len(t),
            "comparisons": len(y),
            "drugs": y.drug.nunique(),
            "extrapolated": int(y.extrapolated.sum()),
            "mae": w @ np.abs(dif),
            "rmse": np.sqrt(w @ dif**2),
            "bias": w @ dif,
            "concordance": concordance,
            "pairs": len(i),
            "worst": y.trial.values[np.abs(dif).argmax(0)],
            "worst_absolute": np.max(abs(dif), axis=0),
        }
    )


def assess(folder, write):
    archive = {
        key: pd.read_csv(HERE / f"{key}_forecast.csv")
        for key in ("clinical", "chemistry", "model")
    }
    expected = archive["chemistry"]
    main = archive["model"].query("layer=='full'")
    pd.testing.assert_frame_equal(
        expected, main[expected.columns].reset_index(drop=True)
    )
    truth = read_effects(folder)
    entries = []
    comparisons = []
    coverage = []
    diagnostics = []
    for mode in ("clinical", "model"):
        forecasts = archive[mode]
        cols = mode_columns(forecasts)
        for layer, frame in forecasts.groupby("layer", sort=False):
            assert (frame[cols] > 0).all().all() and np.isfinite(
                frame[cols].to_numpy()
            ).all()
            wide = combine(frame, truth)
            if layer == "full":
                coverage.append(
                    wide[IDENTITY + ["comparison_kind", "extrapolated"]].assign(
                        available=wide.ratio.notna(), analysis=mode
                    )
                )
                study = wide[wide.ratio.notna()].copy()
                for col in cols:
                    pct = np.log(study[col] / study.ratio)
                    diagnostics.append(
                        study[IDENTITY].assign(analysis=mode, model=col, log_error=pct)
                    )
            for endpoint, g in wide.groupby("endpoint", sort=False):
                for sample, t in subsets(g, mode):
                    info = {
                        "analysis": mode,
                        "layer": layer,
                        "endpoint": endpoint,
                        "subset": sample,
                    }
                    entries.append(measures(t, cols).assign(**info))
                    valid = t[t.ratio.notna()].reset_index(drop=True)
                    if layer == "full" and len(valid.drug.unique()) >= 2:
                        preds = np.log(valid[cols]).assign(
                            train_drugs=valid.train_drugs
                        )
                        primary = "hip_change" if mode == "clinical" else "hip_v17"
                        comparisons.append(paired(valid, preds, primary).assign(**info))
    for name, vals in [
        ("transfer", entries),
        ("transfer_paired", comparisons),
        ("transfer_coverage", coverage),
        ("transfer_errors", diagnostics),
    ]:
        save(name, pd.concat(vals, ignore_index=True), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    assess(a.folder, a.write)
