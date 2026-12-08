"""Score only the archived forecasts, preserving resident clusters, annual budgets and ties."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, csv_file, outcomes, residents
from forecast import BASE, PRIMARY

KEYS = [
    "fall_events",
    "fallers",
    "recurrent_fallers",
    "high_burden",
    "fallers_without_recent_fall",
]


def select(score, order, capacity, weight):
    """Return expected numbers selected per record under random cutoff tie-breaking."""
    if capacity == 0:
        return np.zeros(len(score))
    if capacity == weight.sum():
        return weight.astype(float)
    edge = score[order[np.searchsorted(weight[order].cumsum(), capacity, side="left")]]
    above = score > edge
    tied = score == edge
    fraction = (capacity - weight[above].sum()) / weight[tied].sum()
    return weight * (above + tied * fraction)


def read(cache):
    pred = pd.read_csv(HERE / "forecasts.csv").set_index("source_row")
    data = residents(cache)
    held = data.loc[data.YEAR_T >= 2015]
    assert held.index.equals(pred.index)
    labels = outcomes(cache, held.index)
    assert labels[["PERSON_ID", "YEAR_T"]].equals(held[["PERSON_ID", "YEAR_T"]])
    assert np.array_equal(held[["YEAR_T", "fold"]], pred[["YEAR_T", "fold"]])
    return held.join(labels.FALL_COUNT_NEXT_YEAR), pred.drop(columns=["fold", "YEAR_T"])


def masks(data):
    y = data.FALL_COUNT_NEXT_YEAR.to_numpy()
    assert np.array_equal(y, y.astype(int)) and y.min() >= 0
    return np.column_stack(
        [y, y > 0, y >= 2, y >= 4, (y > 0) & (data.FALL_COUNT_T == 0)]
    ).astype(float)


def annual_allocations(data, pred):
    targets = masks(data)
    totals = []
    allocation_rows = []
    for year, idx in data.groupby("YEAR_T").indices.items():
        weights = np.ones(len(idx), dtype=int)
        for name in pred:
            risk = (
                pred[name].to_numpy()[idx] if name != "random" else np.zeros(len(idx))
            )
            order = np.argsort(-risk, kind="stable")
            for budget in [0.10, 0.25, 0.50, 1.0]:
                capacity = int(np.floor(budget * len(idx)))
                picked = select(risk, order, capacity, weights)
                assert np.isclose(picked.sum(), capacity)
                record = {
                    "year": year,
                    "method": name,
                    "budget": budget,
                    "rows": len(idx),
                    "slots": capacity,
                }
                for k, hits, total in zip(
                    KEYS, picked @ targets[idx], targets[idx].sum(axis=0)
                ):
                    record[k] = hits
                    record[k + "_total"] = int(total)
                totals.append(record)
                if budget == 0.25 and name in [*BASE, PRIMARY]:
                    allocation_rows.extend(
                        zip(data.index[idx], [name] * len(idx), picked)
                    )
    return pd.DataFrame(totals), pd.DataFrame(
        allocation_rows, columns=["source_row", "method", "review_probability"]
    )


def pooled(years):
    out = []
    for period, frame in [
        ("all", years),
        ("2015-17", years[years.year <= 2017]),
        ("2018-20", years[years.year >= 2018]),
        ("omit_2020", years[years.year != 2020]),
    ]:
        for (name, budget), g in frame.groupby(["method", "budget"], sort=False):
            row = {
                "period": period,
                "method": name,
                "budget": budget,
                "slots": g.slots.sum(),
                "rows": g.rows.sum(),
            }
            for k in KEYS:
                row[k] = g[k].sum()
                row[k + "_missed"] = g[k + "_total"].sum() - row[k]
                row[k + "_share"] = (
                    row[k] / g[k + "_total"].sum() if g[k + "_total"].sum() else np.nan
                )
            out.append(row)
    return pd.DataFrame(out)


def bootstrap(data, pred):
    methods = [*BASE, PRIMARY]
    y = data.FALL_COUNT_NEXT_YEAR.to_numpy()
    codes, ids = pd.factorize(data.PERSON_ID, sort=True)
    samples = np.random.default_rng(20261208).multinomial(
        len(ids), np.full(len(ids), 1 / len(ids)), size=2000
    )
    # Aggregate the original and resampled choices, reselecting within each calendar year.
    weights = np.vstack([np.ones(len(ids), dtype=int), samples])
    hits = np.zeros((len(weights), len(methods)))
    for idx in data.groupby("YEAR_T").indices.values():
        scores = pred[methods].iloc[idx].to_numpy(copy=True)
        scores[:, 0] = 0
        orders = np.argsort(-scores, axis=0, kind="stable")
        for i, resident_weight in enumerate(weights):
            multiplicity = resident_weight[codes[idx]]
            capacity = multiplicity.sum() // 4
            for j in range(len(methods)):
                picked = select(scores[:, j], orders[:, j], capacity, multiplicity)
                hits[i, j] += picked @ y[idx]
    event_totals = weights @ np.bincount(codes, weights=y, minlength=len(ids))
    estimates = []
    for j, name in enumerate(methods[:-1]):
        shares = 100 * (hits[:, -1] - hits[:, j]) / event_totals
        low, high = np.quantile(shares[1:], [0.025, 0.975])
        estimates.append(
            {
                "reference": name,
                "difference_events": hits[0, -1] - hits[0, j],
                "difference_share_pp": shares[0],
                "lo95_pp": low,
                "hi95_pp": high,
            }
        )
    return pd.DataFrame(estimates)


def accuracy(data, pred):
    y = data.FALL_COUNT_NEXT_YEAR.to_numpy()
    out = []
    calib = []
    for name in pred:
        score = pred[name].to_numpy()
        out.append(
            {
                "method": name,
                "count_mae": np.abs(y - score).mean(),
                "predicted_mean": score.mean(),
                "observed_mean": y.mean(),
            }
        )
        weights = np.ones(len(y), dtype=int)
        order = np.argsort(-score, kind="stable")
        previous = np.zeros(len(y))
        for q in range(1, 5):
            now = select(score, order, q * len(y) // 4, weights)
            mass = now - previous
            calib.append(
                {
                    "method": name,
                    "quarter_from_highest": q,
                    "n": mass.sum(),
                    "predicted_mean": np.average(score, weights=mass),
                    "observed_mean": np.average(y, weights=mass),
                }
            )
            previous = now
    return pd.DataFrame(out), pd.DataFrame(calib)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    data, pred = read(a.cache)
    annual, allocation = annual_allocations(data, pred)
    csv_file(annual, "annual_scores.csv", a.write)
    csv_file(allocation, "quarter_allocations.csv", a.write)
    csv_file(pooled(annual), "policy_scores.csv", a.write)
    csv_file(bootstrap(data, pred), "paired_intervals.csv", a.write)
    error, calib = accuracy(data, pred)
    csv_file(error, "count_accuracy.csv", a.write)
    csv_file(calib, "calibration.csv", a.write)
    hist = pd.DataFrame(masks(data), columns=KEYS, index=data.index)
    hist["recent_falls"] = np.minimum(data.FALL_COUNT_T, 2).astype(int)
    hist["resident_years"] = 1
    csv_file(
        hist.groupby("recent_falls").sum().reset_index(), "history_groups.csv", a.write
    )
