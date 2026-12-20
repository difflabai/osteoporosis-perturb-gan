"""Separate ordering within one scan day from ordering single studies across days."""

import argparse
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

import blood_axes as ba
import blood_controls as bc
import blood_data as bd
import blood_dates as dates
import blood_fit as bf
import blood_headers as bh
import blood_subsets as bs


def counts(s, y, days):
    a = np.flatnonzero(y == 1)
    b = np.flatnonzero(y == 0)
    w = s[a, None] - s[None, b]
    ok = days[a, None] == days[None, b]
    result = {"auc": roc_auc_score(y, s)}
    for tag, mask in [("all", np.ones_like(ok)), ("same", ok), ("different", ~ok)]:
        result[tag + "_n"] = mask.sum()
        result[tag + "_wins"] = np.sum(w[mask] > 0)
        result[tag + "_ties"] = np.sum(w[mask] == 0)
        result[tag + "_auc"] = (
            np.mean((w[mask] > 0) + 0.5 * (w[mask] == 0)) if mask.any() else np.nan
        )
    np.testing.assert_allclose(result["all_auc"], result["auc"])
    return result


def evaluate(tag, x, y, day, directions, test=None):
    if test is None:
        test = np.arange(len(y))
    for k in dates.TESTS:
        scores = x[test] @ ba.unit(directions[k])
        info = counts(scores, y[test], day[test])
        yield {
            **tag,
            "method": k,
            "held": len(test),
            "mixed_days": dates.timing(y[test], day[test])["mixed"],
            **info,
        }


def untouched(g, folder, axes, sub):
    # Reuse stored ordinary fits for the first series. In the other series
    # the scores use all arrays as a test of the first series directions.
    for series in bh.SOURCE:
        for n, scope, x, y, genes, frame, _ in dates.matrices(g, folder, series):
            day = frame.day.to_numpy()
            if n == dates.FIRST:
                scope_key = "full" if scope == "post" else scope
                root = bf.NET if scope == "post" else bs.NET
                for i, (tr, te) in enumerate(dates.splits(y, n)):
                    with patch.object(bf, "NET", root):
                        out, _ = ba.outputs(n, x, y, genes, i, scope_key, tr, te)
                    record = {
                        "source": scope,
                        "evaluation": scope,
                        "series": n,
                        "training": "participant_split",
                        "fold": i,
                    }
                    yield from evaluate(record, x, y, day, out, te)
            else:
                for source in dates.SCOPES:
                    key = "full" if source == "post" else source
                    bank = axes if source == "post" else sub
                    out = {
                        k: bank.loc[genes, f"{dates.FIRST}_{key}_{k}"].to_numpy()
                        for k in dates.TESTS
                    }
                    record = {
                        "source": source,
                        "evaluation": scope,
                        "series": n,
                        "training": "other_platform",
                        "fold": -1,
                    }
                    yield from evaluate(record, x, y, day, out)


def extra(g, folder):
    rows = []
    training = []
    adjusted = []
    for n, tag, x, y, genes, frame, i, tr, te in dates.jobs(g, folder):
        day = frame.day.to_numpy()
        if tag == dates.ADJUST:
            scope = "post"
            mode = "preparation_control"
        else:
            scope = tag
            mode = "day_split"
            if set(day[te]) & set(day[tr]):
                raise ValueError("Leaked day")
        with patch.object(bf, "NET", dates.NET):
            out, log = ba.outputs(n, x, y, genes, i, tag, tr, te)
        training.extend(log)
        record = {
            "source": scope,
            "evaluation": scope,
            "series": n,
            "training": mode,
            "fold": i,
        }
        rows.extend(evaluate(record, x, y, day, out, te))
        if tag == dates.ADJUST:
            adjusted.append(out)
    if len(adjusted) != 3:
        raise ValueError("Missing adjustment")
    avg = {k: np.mean([a[k] for a in adjusted], axis=0) for k in dates.TESTS}
    for n, scope, x, y, genes, frame, _ in dates.matrices(g, folder, dates.SECOND):
        np.testing.assert_array_equal(genes, bd.cd.read(bd.B / "genes.csv.gz").gene)
        record = {
            "source": "post",
            "evaluation": scope,
            "series": n,
            "training": "preparation_transfer",
            "fold": -1,
        }
        rows.extend(evaluate(record, x, y, frame.day.to_numpy(), avg))
    return pd.DataFrame(rows), pd.DataFrame(training)


def association(g, folder):
    n = dates.FIRST
    m, panel = bc.arrays(g, n)
    train = bd.training(n, m)
    c = panel["other"].loc[train.index].to_numpy()
    x, y, genes = bd.load_training(folder, n)
    frame, _ = bh.dates(g, folder, n)
    order = frame.loc[train.index].scan.astype("int64").values
    folds = dates.splits(y, n)
    _, q = bc.diagnose(c, y, folds)
    rows = []
    for i, (tr, te) in enumerate(folds):
        out, _ = ba.outputs(n, x, y, genes, i, "full", tr, te)
        for k in dates.TESTS:
            s = x[te] @ ba.unit(out[k])
            rows.append(
                {
                    "method": k,
                    "fold": i,
                    "n": len(te),
                    "preparation": spearmanr(s, q[i]).statistic,
                    "time": spearmanr(s, order[te]).statistic,
                    "prep_time": spearmanr(q[i], order[te]).statistic,
                }
            )
    return pd.DataFrame(rows)


def summary(frame):
    rows = []
    for group, t in frame.groupby(
        ["series", "source", "evaluation", "training", "method"]
    ):
        info = dict(
            zip(
                ["series", "source", "evaluation", "training", "method"],
                group,
                strict=True,
            )
        )
        r = {"folds": len(t), "mean_auc": t.auc.mean(), "n": t.held.sum()}
        for k in ("all", "same", "different"):
            count = t[k + "_n"].sum()
            credit = t[k + "_wins"].sum() + 0.5 * t[k + "_ties"].sum()
            r[k + "_pairs"] = count
            r[k + "_credit"] = credit
            r[k + "_auc"] = credit / count if count else np.nan
        rows.append({**info, **r})
    return pd.DataFrame(rows)


def run(g, folder, check):
    bf.eligible()
    dates.lock(g, folder, True)
    axes = ba.frozen()
    bs.publish(g, folder, True)
    sub = bd.cd.read(bs.EX / "axes.csv.gz").set_index("gene")
    main = pd.DataFrame(untouched(g, folder, axes, sub))
    comparison, tracking = extra(g, folder)
    report = pd.concat([main, comparison], ignore_index=True)
    results = summary(report)
    for key, t in [
        ("scores", report),
        ("results", results),
        ("tracking", tracking),
        ("associations", association(g, folder)),
    ]:
        bd.publish(f"timing/{key}.csv", t, check)
    print(
        results[
            (results.method == "generated") & (results.source == results.evaluation)
        ][
            ["series", "source", "training", "mean_auc", "same_pairs", "same_auc"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    run(a.raw, a.folder, a.check)
