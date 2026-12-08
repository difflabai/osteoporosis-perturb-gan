"""Verify joint rounding, predicted risks, and fixed-capacity yields by alternate calculations."""

import argparse
import xml.etree.ElementTree as ET
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd
from source import HERE, paper


def table_checks(folder):
    # Independent HTML table reader and nearest-decimal inequality.
    root = paper(folder, "test")
    node = root.find(".//table-wrap[@id='Tab3']/table")
    matrix = pd.read_html(StringIO(ET.tostring(node, encoding="unicode")))[0]
    evidence = pd.read_csv(HERE / "validation.csv")
    for offset, province in [(2, "BC"), (3, "MB")]:
        group = evidence.query("province==@province").set_index("level")
        for i in range(8):
            row = group.loc[i + 1]
            valid = np.arange(1, int(row.province_total) + 1)
            for col, field in [(offset, "hip"), (offset + 3, "all_fracture")]:
                count, percent = str(matrix.iloc[i, col]).split()
                count = int(count)
                percent = float(percent.strip("()"))
                assert count == row[field]
                scaled = 100 * count / valid
                valid = valid[
                    (scaled >= percent - 0.05 - 1e-12)
                    & (scaled < percent + 0.05 - 1e-12)
                ]
            assert (min(valid), max(valid)) == (row.n_low, row.n_high)
        assert (
            group.loc[0, "n_low"]
            == group.loc[0, "n_high"]
            == {"BC": 169, "MB": 87}[province]
        )
        assert group.hip.sum() == int(str(matrix.iloc[-1, offset]).split()[0])


def check_archive(mode, source, forecast):
    source = pd.read_csv(HERE / source)
    saved = pd.read_csv(HERE / forecast)
    prior = source.hip.sum() / source.residents.sum()
    probs = []
    for seed in [22, 251]:
        with np.load(HERE / "weights" / f"{mode}-primary-{seed}.npz") as state:
            masses = []
            for cls in ["hip", "other"]:
                x = (
                    state[f"draws_{cls}_3000"].astype(float) * state["sd"]
                    + state["mean"]
                )
                count = np.histogram(
                    x, bins=np.r_[-np.inf, np.arange(1.5, 8, 1.0), np.inf]
                )[0]
                masses.append((count + 0.5) / (4096 + 4))
        odds = masses[0] / masses[1] * prior / (1 - prior)
        probs.append(odds / (1 + odds))
    target = saved.query(
        "method==@mode and setting=='primary' and seed=='ensemble' and step==3000"
    ).risk
    np.testing.assert_allclose(np.mean(probs, axis=0), target, atol=1e-10)


def replay_queues(prefix):
    forecasts = pd.read_csv(HERE / f"{prefix}forecasts.csv")
    evidence = pd.read_csv(HERE / "validation.csv")
    result = pd.read_csv(HERE / f"{prefix}queues.csv")
    jobs = result.query("seed in ['source','ensemble'] and step in [0,3000]").groupby(
        ["method", "setting", "province", "missing_policy", "endpoint"]
    )
    for (method, setting, province, policy, endpoint), rows in jobs:
        f = forecasts.query(
            "method==@method and setting==@setting and seed in ['source','ensemble'] and step in [0,3000]"
        ).sort_values("level")
        e = evidence.query("province==@province").sort_values("level")
        rank = f.rank_by.to_numpy()
        if e.level.min() == 0:
            missing = (
                rank[0]
                if method == "uniform"
                else (-np.inf if policy == "scored first" else np.inf)
            )
            rank = np.r_[missing, rank]
        hi = e.n_high.to_numpy()
        cases = e[endpoint].to_numpy()
        total = int(e.province_total.iloc[0])
        extremes = []
        for order in [np.argsort(rank), np.argsort(-rank)]:
            sizes = e.n_low.to_numpy().copy()
            for i in order:
                sizes[i] += min(hi[i] - sizes[i], total - sizes.sum())
            assert sizes.sum() == total
            used = 0
            sums = np.zeros(len(rows))
            for r in sorted(set(rank), reverse=True):
                mask = rank == r
                size = sizes[mask].sum()
                sums += (
                    np.clip((rows.reviewed.to_numpy() - used) / size, 0, 1)
                    * cases[mask].sum()
                )
                used += size
            extremes.append(sums)
        np.testing.assert_allclose(
            np.min(extremes, axis=0), rows.captured_low, atol=1e-7
        )
        np.testing.assert_allclose(
            np.max(extremes, axis=0), rows.captured_high, atol=1e-7
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    a = p.parse_args()
    table_checks(a.folder)
    check_archive("conditional", "development.csv", "forecasts.csv")
    check_archive("retabulated", "retabulated.csv", "retabulated_forecasts.csv")
    for prefix in ["", "retabulated_"]:
        replay_queues(prefix)
    print(
        "Confirmed provincial denominators, both trained risk ensembles and review bounds."
    )
