"""Forecast late fracture risks using only a frozen prefix of randomized follow-up."""

import argparse
import csv

import numpy as np
from curves import ARMS, ROOT, csv_string


def project(anchor, increments):
    return 1 - (1 - anchor) * np.exp(-np.sum(increments, axis=0) / 1000)


def forecasts(cut, horizons):
    with (ROOT / "early_quarters.csv").open() as handle:
        rows = [r for r in csv.DictReader(handle) if int(r["quarter"]) <= cut]

    def column(name):
        return np.array([float(r[name]) for r in rows]).reshape(2, cut).T

    hazards = column("increment_per_1000")
    anchor = column("cumulative_risk")[-1]
    model_means = {}
    for variant in ("primary", "challenger"):
        for step in (750, 1500, 3000):
            for repeat in (0, 1):
                estimates = []
                for seed in (22, 251):
                    with np.load(
                        ROOT / "weights" / f"q{cut}-{variant}-{seed}.npz"
                    ) as state:
                        value = state[f"increment_{step}_{repeat}"]
                    estimates.append(value)
                    model_means[(variant, step, repeat, str(seed))] = value
                model_means[(variant, step, repeat, "mean")] = np.mean(
                    estimates, axis=0
                )
    output = []
    for horizon in horizons:
        future = np.arange(cut + 1, int(horizon * 4) + 1)
        n = len(future)
        means = hazards.mean(axis=0)
        pooled = np.full(2, means.mean())
        predictions = {}

        for method, inc in (
            ("per_arm_mean", means),
            ("last_four", hazards[-4:].mean(axis=0)),
            ("pooled_mean", pooled),
        ):
            predictions[method, 0, 0, "na"] = project(anchor, [n * inc])
        # Parallel risk increments preserve the absolute difference at the cutoff.
        predictions["fixed_difference", 0, 0, "na"] = anchor + (1 - anchor.mean()) * (
            -np.expm1(-n * pooled / 1000)
        )
        trend = np.polyfit(np.arange(1, cut + 1), hazards, 1)
        predictions["linear_trend", 0, 0, "na"] = project(
            anchor, np.maximum(0, future[:, None] * trend[0] + trend[1])
        )
        for key, value in model_means.items():
            predictions[key] = project(anchor, [n * value])
        for (method, step, repeat, seed), risk in predictions.items():
            assert np.all((risk >= 0) & (risk <= 1))
            output.append(
                dict(
                    cut_quarter=cut,
                    year=horizon,
                    method=method,
                    step=step,
                    draw_repeat=repeat,
                    seed=seed,
                    **{a: float(v) for a, v in zip(ARMS, risk, strict=True)},
                    prevented_per_1000=(risk[1] - risk[0]) * 1000,
                )
            )
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    write = p.parse_args().write
    for cut, years, name in [
        (6, (1.75, 2, 2.25, 2.5), "development_forecasts"),
        (10, (3, 4, 5), "late_forecasts"),
    ]:
        path = ROOT / f"{name}.csv"
        result = csv_string(forecasts(cut, years))
        if write:
            path.write_text(result)
        else:
            assert path.read_text() == result
    print("Verified forecasts for the development and reserved periods.")
