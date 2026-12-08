"""Forecast each held-out donor from its baseline and that fold's training data."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CEILINGS = (0.9, 1.0, 1.1)
STEPS = (750, 1500, 3000)


def table(frame, name, write):
    text = frame.to_csv(index=False, lineterminator="\n", float_format="%.10g")
    path = HERE / name
    if write:
        path.write_text(text)
    else:
        assert path.read_text() == text, name


def predict(write):
    rows = []
    for fold in range(3):
        source = HERE / f"source_{fold}.csv"
        train = pd.read_csv(source)
        test = pd.read_csv(HERE / f"inputs_{fold}.csv")
        assert set(train.point).isdisjoint(test.point)
        x = train.baseline_eroded_pct.to_numpy()
        y = train.log10_ic50.to_numpy()
        cuts = np.quantile(x, [1 / 3, 2 / 3])
        band = np.digitize(x, cuts)
        slope, intercept = np.polyfit(x, y, 1)
        residual = y - (intercept + slope * x)
        fits = {}
        for variant in ("primary", "challenger"):
            by_seed = {}
            for seed in (22, 251):
                with np.load(
                    HERE / "weights" / f"fold{fold}-{variant}-{seed}.npz"
                ) as f:
                    assert (
                        str(f["source_sha256"])
                        == hashlib.sha256(source.read_bytes()).hexdigest()
                    )
                    np.testing.assert_array_equal(f["cut"], cuts)
                    by_seed[seed] = {s: f[f"logdraw_{s}"] for s in STEPS}
            for step in STEPS:
                fits[variant, step] = np.concatenate(
                    [by_seed[k][step] for k in (22, 251)], axis=1
                )
        for r in test.itertuples():
            b = np.digitize(r.baseline_eroded_pct, cuts)
            estimates = {
                ("training_median", 0): y,
                ("training_tertile", 0): y[band == b],
                ("linear_residuals", 0): intercept
                + slope * r.baseline_eroded_pct
                + residual,
            }
            estimates.update({key: val[b] for key, val in fits.items()})
            for (method, step), draws in estimates.items():
                for limit in CEILINGS:
                    rows.append(
                        (
                            r.point,
                            fold,
                            r.baseline_eroded_pct,
                            b,
                            method,
                            step,
                            limit,
                            np.median(draws),
                            np.mean(draws > np.log10(limit)),
                        )
                    )
    table(
        pd.DataFrame(
            rows,
            columns=[
                "point",
                "fold",
                "baseline_eroded_pct",
                "source_tertile",
                "method",
                "updates",
                "ceiling_um",
                "predicted_log10_ic50",
                "p_above",
            ],
        ),
        "forecasts.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    predict(p.parse_args().write)
