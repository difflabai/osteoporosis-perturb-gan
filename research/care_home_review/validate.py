"""Recover geographic holdout counts and integer bounds on each published stratum size."""

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from source import HERE, count_range, paper, records, table


def parse(cell):
    match = re.fullmatch(r"(\d+) \(([\d.]+)\)", cell)
    return int(match[1]), match[2]


def compatible_n(events, pct, total):
    valid = []
    for n in range(max(1, events), total + 1):
        low, high = count_range(n, pct)
        if low <= events <= high:
            valid.append(n)
    return set(valid)


def validate(folder, write, training=False):
    root = paper(folder, "test")
    data = records(root, "Tab3")
    header = " ".join(
        "".join(root.find(".//table-wrap[@id='Tab2']//thead").itertext()).split()
    )
    rows = []
    narrative = " ".join(" ".join(root.find(".//body").itertext()).split())
    match = re.search(
        r"703 \(ON = (\d+), BC = (\d+) and MB = (\d+)\) were not included", narrative
    )
    missing = dict(zip(["ON", "BC", "MB"], map(int, match.groups()), strict=True))
    provinces = [(1, "ON")] if training else [(2, "BC"), (3, "MB")]
    for col, province in provinces:
        total = int(
            re.search(province + r" \(N = ([\d,]+)\)", header)[1].replace(",", "")
        )
        items = []
        for row in data[:-1]:
            h, p = parse(row[col])
            a, q = parse(row[col + 3])
            opts = compatible_n(h, p, total) & compatible_n(a, q, total)
            if not opts:
                raise ValueError(f"No shared denominator at {province} level {row[0]}")
            low, high = min(opts), max(opts)
            assert len(opts) == high - low + 1
            items.append((province, total, int(row[0]), h, a, p, q, low, high))
        hip_total = parse(data[-1][col])[0]
        all_total = parse(data[-1][col + 3])[0]
        missing_hip = hip_total - sum(x[3] for x in items)
        missing_all = all_total - sum(x[4] for x in items)
        assert 0 <= missing_hip <= missing_all
        unscored_low = max(missing_all, total - sum(x[-1] for x in items))
        unscored_high = total - sum(x[-2] for x in items)
        assert unscored_low <= missing[province] <= unscored_high
        unscored_low = unscored_high = missing[province]
        if training:
            frame = pd.DataFrame(
                items,
                columns=[
                    "province",
                    "total",
                    "level",
                    "hip",
                    "all_fracture",
                    "hip_percent",
                    "all_percent",
                    "n_low",
                    "n_high",
                ],
            )
            center = (frame.n_low.to_numpy() + frame.n_high.to_numpy()) / 2
            n = np.floor(center).astype(int)
            target = total - missing[province]
            while n.sum() != target:
                direction = 1 if n.sum() < target else -1
                valid = (
                    n < frame.n_high.to_numpy()
                    if direction == 1
                    else n > frame.n_low.to_numpy()
                )
                cost = np.where(valid, 2 * direction * (n - center) + 1, np.inf)
                n[cost.argmin()] += direction
            frame["residents"] = n
            frame["risk_low"] = frame.hip / frame.n_high
            frame["risk_high"] = frame.hip / frame.n_low
            table(frame, "retabulated.csv", write)
            return
        items.insert(
            0,
            (
                province,
                total,
                0,
                missing_hip,
                missing_all,
                np.nan,
                np.nan,
                unscored_low,
                unscored_high,
            ),
        )
        rows.extend(items)
    internal = pd.read_csv(HERE / "internal.csv")
    for x in internal.itertuples():
        rows.append(
            (
                "ON internal",
                int(internal.residents.sum()),
                x.level,
                x.hip,
                np.nan,
                x.printed_percent,
                np.nan,
                x.residents,
                x.residents,
            )
        )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "province",
                "province_total",
                "level",
                "hip",
                "all_fracture",
                "hip_percent",
                "all_percent",
                "n_low",
                "n_high",
            ],
        ),
        "validation.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    p.add_argument("--training", action="store_true")
    a = p.parse_args()
    validate(a.folder, a.write, a.training)
