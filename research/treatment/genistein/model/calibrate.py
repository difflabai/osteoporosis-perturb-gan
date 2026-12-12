"""One precommitted four-dose calibration and six complementary half-split comparisons."""

import argparse
import itertools
from pathlib import Path

import numpy as np
import pandas as pd

from prepare import GEO, GPL, HERE, MEASURED, expression, mapping, save, variables
from priority import MEASURED_KEYS, alignment, centered


def assign(measured, predicted):
    """Match each measured dose to a prediction, both as a one-to-one set and one by one."""
    assert measured.shape == predicted.shape and measured.shape[1] == 4
    sim = alignment(centered(measured), centered(predicted))
    values = np.array(
        [sim[range(4), order].sum() for order in itertools.permutations(range(4))]
    )
    best = np.argmax(sim, axis=1)
    ties = (sim >= sim.max(axis=1, keepdims=True) - 1e-12).sum(axis=1) > 1
    best[ties] = -1
    correct = (best == np.arange(4)).sum()
    rank = (values >= values[0] - 1e-12).sum()
    return (
        {
            "diagonal_sum": values[0],
            "best_other_sum": values[1:].max(),
            "at_least_as_good": int(rank),
            "n_permutations": len(values),
            "exact_fraction": rank / len(values),
            "correct": int(correct),
            "ties": int(ties.sum()),
            "passes": bool(rank == 1 and correct >= 3),
        },
        sim,
        best,
    )


def profile(x, meta, t, reps):
    keep = meta[(meta.h == t) & meta.rep.isin(reps)]
    col = {}
    for u in ["0", *MEASURED]:
        ids = keep.loc[keep.um == u, "accession"]
        assert len(ids) == len(reps) and ids.is_unique
        col[u] = x[ids].mean(axis=1)
    return pd.DataFrame({"genistein@" + u: col[u] - col["0"] for u in MEASURED})


def compare(measured, prediction):
    assert prediction.index.is_unique and measured.index.is_unique
    assert list(measured) == list(prediction) == MEASURED_KEYS
    ix = measured.index.intersection(prediction.index)
    a = measured.loc[ix].to_numpy()
    b = prediction.loc[ix].to_numpy()
    result, m, guesses = assign(a, b)
    direct = np.diag(alignment(a, b))
    common = alignment(a, b.mean(axis=1, keepdims=True))[:, 0]
    high = alignment(a, b[:, [-1]])[:, 0]
    detail = []
    for i, u in enumerate(MEASURED):
        detail.append(
            {
                "measured_um": u,
                "nearest_um": MEASURED[guesses[i]] if guesses[i] >= 0 else "tie",
                "raw_cosine": direct[i],
                "dose_mean": common[i],
                "ten_um": high[i],
                **{"centered_" + v: m[i, j] for j, v in enumerate(MEASURED)},
            }
        )
    return {
        "genes": len(ix),
        **result,
        "mean_raw": direct.mean(),
        "mean_common": common.mean(),
        "mean_high": high.mean(),
    }, detail


def audit(meta, signal, forecasts):
    rows = []
    detail = []
    for t in (24, 8, 48):
        target = profile(signal, meta, t, [1, 2, 3, 4])

        def add(key, truth, model, t=t):
            result, m = compare(truth, model)
            header = {"hour": t, "comparison": key}
            rows.append({**header, **result})
            detail.extend([{**header, **r} for r in m])

        for label, f in forecasts.items():
            add(label, target, f)
        for first in itertools.combinations([1, 2, 3, 4], 2):
            second = sorted(set(range(1, 5)) - set(first))
            a = profile(signal, meta, t, first)
            b = profile(signal, meta, t, second)
            add("half_" + "".join(map(str, first)), a, b)
    return pd.DataFrame(rows), pd.DataFrame(detail)


def finish(summary, criteria):
    main = summary[(summary.hour == 24) & (summary.comparison == "extended_decoded")]
    passed = main.passes.item()
    return criteria.assign(
        assignment=passed, qualifies=passed & criteria.tissue_criteria
    )


def read_forecasts():
    """Require both sets of forecasts before accessing the held microarray."""
    tables = {}
    summary = {}
    for label in ("short", "extended"):
        path = HERE / label
        frame = pd.read_csv(path / "forecast.csv.gz", index_col="gene")
        assert frame.shape[1] == 16 and frame.index.is_unique
        summary[label] = pd.read_csv(path / "criteria.csv")
        for method in ("decoded", "rank"):
            x = frame.filter(regex="^" + method + "_").rename(
                columns=lambda c: c.split("_", 1)[1]
            )
            assert len(x.columns) == 8
            tables[label + "_" + method] = x[MEASURED_KEYS]
    ix = tables["extended_decoded"].index
    assert all(t.index.equals(ix) for t in tables.values())
    return tables, summary["extended"]


def run(args):
    forecasts, criteria = read_forecasts()
    meta = variables(args.folder / GEO)
    save("design.csv", meta, False)
    raw = expression(args.folder / GEO, meta, mapping(args.platform / GPL))
    x = raw.loc[forecasts["extended_decoded"].index]
    results, detail = audit(meta, x, forecasts)
    decision = finish(results, criteria)
    for name, frame in [
        ("match.csv", results),
        ("similarities.csv", detail),
        ("decision.csv", decision),
    ]:
        save(name, frame, args.write)
    print(results[results.hour == 24].round(4).to_string(index=False))
    print(decision.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("platform", type=Path)
    parser.add_argument("--write", action="store_true")
    run(parser.parse_args())
