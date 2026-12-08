"""Bound review yield over integer stratum sizes compatible with the published totals."""

import argparse

import numpy as np
import pandas as pd
from source import HERE, table


def linear_range(coeff, low, high, total):
    """Allocate remaining residents to best/worst coefficients, respecting all stratum bounds."""

    def extremum(order):
        n = low.copy()
        remaining = total - int(n.sum())
        for i in order:
            delta = min(remaining, high[i] - n[i])
            n[i] += delta
            remaining -= delta
        assert remaining == 0
        return n @ coeff

    order = np.argsort(coeff)
    return extremum(order), extremum(order[::-1])


def parts(order):
    for score in sorted(set(order), reverse=True):
        yield order > score, order == score, order < score


def capture(order, events, low, high, total, budget):
    """Every feasible within-tie fraction follows from group sizes and the fixed population."""
    smallest, largest = np.inf, -np.inf
    for before, tied, after in parts(order):
        above_min, above_max = low[before].sum(), high[before].sum()
        below_min, below_max = low[after].sum(), high[after].sum()
        sizes = np.arange(max(1, low[tied].sum()), high[tied].sum() + 1)
        lower = np.maximum.reduce(
            [np.full_like(sizes, above_min), total - sizes - below_max, budget - sizes]
        )
        upper = np.minimum.reduce(
            [
                np.full_like(sizes, above_max),
                total - sizes - below_min,
                np.full_like(sizes, budget),
            ]
        )
        valid = lower <= upper
        if not valid.any():
            continue
        min_frac = np.min((budget - upper[valid]) / sizes[valid])
        max_frac = np.max((budget - lower[valid]) / sizes[valid])
        baseline = events[before].sum()
        smallest = min(smallest, baseline + min_frac * events[tied].sum())
        largest = max(largest, baseline + max_frac * events[tied].sum())
    assert np.isfinite(smallest) and smallest <= largest
    return smallest, largest


def target_work(order, events, low, high, total, target):
    for before, tied, _ in parts(order):
        need = target * events.sum() - events[before].sum()
        if 0 < need <= events[tied].sum():
            inclusion = before.astype(float) + tied * (need / events[tied].sum())
            return linear_range(inclusion, low, high, total)
    raise ValueError("Unattainable capture target")


def run(write, retabulated=False):
    prefix = "retabulated_" if retabulated else ""
    forecasts = pd.read_csv(HERE / (prefix + "forecasts.csv"))
    evidence = pd.read_csv(HERE / "validation.csv")
    if retabulated:
        evidence = evidence[evidence.province != "ON internal"]
    fallback = float(forecasts.loc[forecasts.method == "uniform", "risk"].iloc[0])
    summary = []
    queues = []
    for province, cohort in evidence.groupby("province"):
        cohort = cohort.sort_values("level")
        total = int(cohort.province_total.iloc[0])
        low = cohort.n_low.to_numpy()
        high = cohort.n_high.to_numpy()
        hip = cohort.hip.to_numpy()
        for keys, group in forecasts.groupby(["method", "setting", "seed", "step"]):
            group = group.sort_values("level")
            risk = group.risk.to_numpy()
            rank = group.rank_by.to_numpy()
            absent = cohort.level.to_numpy() == 0
            orders = {"scored first": rank}
            if absent.any():
                risk = np.r_[fallback, risk]
                if keys[0] == "uniform":
                    orders = {"scored first": np.repeat(rank[0], len(cohort))}
                else:
                    orders = {
                        "scored first": np.r_[-np.inf, rank],
                        "unscored first": np.r_[np.inf, rank],
                    }
            for policy, rank in orders.items():
                for end in ["hip", "all_fracture"]:
                    ev = cohort[end].to_numpy()
                    if not np.isfinite(ev).all():
                        continue
                    for fraction in [0.10, 0.25, 0.50]:
                        budget = int(total * fraction)
                        lo, hi = capture(rank, ev, low, high, total, budget)
                        queues.append(
                            (
                                *keys,
                                province,
                                policy,
                                end,
                                fraction,
                                ev.sum(),
                                budget,
                                lo,
                                hi,
                                lo / ev.sum(),
                                hi / ev.sum(),
                            )
                        )
                if policy == "scored first":
                    work = target_work(rank, hip, low, high, total, 0.80)
            select = (risk >= 0.05) & ~absent
            reviews = linear_range(select, low, high, total)
            brier = np.array(linear_range(risk**2, low, high, total)) + hip @ (
                1 - 2 * risk
            )
            scored = ~absent
            scored_const = hip[scored] @ (1 - 2 * risk[scored])
            assert (low[absent] == high[absent]).all()
            scored_total = total - low[absent].sum()
            scored_brier = (
                np.array(linear_range(scored * risk**2, low, high, total))
                + scored_const
            ) / scored_total
            forecasts_total = linear_range(risk, low, high, total)
            summary.append(
                (
                    *keys,
                    province,
                    total,
                    hip.sum(),
                    *work,
                    *reviews,
                    hip[select].sum(),
                    *(brier / total),
                    *forecasts_total,
                    *scored_brier,
                )
            )
    table(
        pd.DataFrame(
            queues,
            columns=[
                "method",
                "setting",
                "seed",
                "step",
                "province",
                "missing_policy",
                "endpoint",
                "fraction",
                "events",
                "reviewed",
                "captured_low",
                "captured_high",
                "sensitivity_low",
                "sensitivity_high",
            ],
        ),
        prefix + "queues.csv",
        write,
    )
    table(
        pd.DataFrame(
            summary,
            columns=[
                "method",
                "setting",
                "seed",
                "step",
                "province",
                "total",
                "hip",
                "reviews_for_80_low",
                "reviews_for_80_high",
                "reviews_at_5pct_low",
                "reviews_at_5pct_high",
                "hips_at_5pct",
                "brier_low",
                "brier_high",
                "predicted_hips_low",
                "predicted_hips_high",
                "scored_brier_low",
                "scored_brier_high",
            ],
        ),
        prefix + "results.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    p.add_argument("--retabulated", action="store_true")
    args = p.parse_args()
    run(args.write, args.retabulated)
