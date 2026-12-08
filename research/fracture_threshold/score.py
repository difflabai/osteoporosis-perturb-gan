"""Compare local recommendation and outcome jumps using frozen risk adjustment."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import HERE, HORIZON, baseline, censor_weights, endpoint, followup, table

METHODS = [
    "incidence",
    "age_logistic",
    "logistic",
    *[
        f"{v}_{s}"
        for v in ("primary", "challenger")
        for s in (750, 1500, 3000, "fresh")
    ],
]
WINDOWS = {
    "primary": (0.5, 0, 0),
    "narrow": (0.25, 0, 0),
    "wide": (0.75, 0, 0),
    "donut": (0.5, 0.05, 0),
    "month2": (0.5, 0, 2),
}


def intercept_weights(x, h):
    k = 1 - np.abs(x) / h
    s0, s1, s2 = k.sum(), k @ x, k @ x**2
    den = s0 * s2 - s1**2
    assert den > 0
    return k * (s2 - s1 * x) / den


def group_arrays(frame):
    bmi = frame.bmi.to_numpy().copy()
    bmi[frame.bmi_missing == 1] = np.nan
    fixed = frame[["recommend", "age", "female", "bmi_missing"]].to_numpy()
    ft, fs = endpoint(frame)
    dt, ds = endpoint(frame, death=True)
    return (
        frame.distance.to_numpy(),
        fixed,
        bmi,
        ft,
        fs,
        dt,
        ds,
        frame[METHODS].to_numpy(),
    )


def side(arrays, h, indices):
    x, fixed, bmi, ft, fs, dt, ds, pred = [a[indices] for a in arrays]
    coef = intercept_weights(x, h)
    y, w = censor_weights(ft, fs)
    death, dw = censor_weights(dt, ds)
    risk = coef @ (y * w)
    observed = np.isfinite(bmi)
    value = intercept_weights(x[observed], h) @ bmi[observed]
    return np.r_[
        coef @ fixed,
        value,
        risk,
        coef @ (death * dw),
        coef @ ((ft < HORIZON) & (fs == 0)),
        risk - coef @ pred,
    ]


def compare(frame, h, rng):
    arms = [
        group_arrays(frame[frame.eligible == side_value])
        for side_value in [True, False]
    ]
    sizes = [len(a[0]) for a in arms]
    names = [
        "recommend",
        "age",
        "female",
        "bmi_missing",
        "bmi_observed",
        "fracture",
        "mortality",
        "early_censor",
        *[f"fracture_{m}" for m in METHODS],
    ]
    estimate = np.vstack([side(a, h, np.arange(n)) for a, n in zip(arms, sizes)])
    boot = np.empty((2000, len(names)))
    for i in range(len(boot)):
        results = [side(a, h, rng.integers(n, size=n)) for a, n in zip(arms, sizes)]
        boot[i] = results[0] - results[1]
    lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
    return pd.DataFrame(
        {
            "measure": names,
            "eligible_intercept": estimate[0],
            "ineligible_intercept": estimate[1],
            "jump": estimate[0] - estimate[1],
            "lower": lo,
            "upper": hi,
        }
    )


def describe(group):
    ft, fs = endpoint(group)
    y, w = censor_weights(ft, fs)
    return {
        "n": len(group),
        "recommend": int(group.recommend.sum()),
        "fracture": int(y.sum()),
        "death_no_fracture": int(((ft <= HORIZON) & (fs == 2)).sum()),
        "early_censor": int(((ft < HORIZON) & (fs == 0)).sum()),
        "two_year_incidence": np.mean(y * w),
        "mean_age": group.age.mean(),
    }


def score(cache, write):
    cohort = baseline(cache).query("held")
    forecast = pd.read_csv(HERE / "forecasts.csv").set_index("workbook_row")
    assert cohort.index.equals(forecast.index) and cohort.index.is_unique
    np.testing.assert_allclose(cohort.score, forecast.score, atol=1e-8)
    np.testing.assert_array_equal(cohort.recommend, forecast.recommend)
    group = cohort.join(followup(cache, cohort.index)).join(forecast[METHODS])
    rng = np.random.default_rng(608172)
    contrasts, counts, accuracy = [], [], []
    for name, (band, donut, landmark) in WINDOWS.items():
        selected = group.distance.abs().le(band)
        if donut:
            selected &= group.distance.abs().gt(donut)
        if landmark:
            selected &= group.fracture_month.gt(landmark) & group.death_month.gt(
                landmark
            )
        frame = group[selected]
        contrasts.append(compare(frame, band, rng).assign(window=name))
        for elig, g in frame.groupby("eligible"):
            counts.append({"window": name, "eligible": elig, **describe(g)})
        if name in ("primary", "wide"):
            loss = np.zeros(len(METHODS))
            for _, g in frame.groupby("eligible"):
                y, w = censor_weights(*endpoint(g))
                loss += w @ (g[METHODS].to_numpy() - y[:, None]) ** 2
            for method, error in zip(METHODS, loss / len(frame)):
                accuracy.append(
                    {
                        "window": name,
                        "method": method,
                        "brier": error,
                        "mean_prediction": frame[method].mean(),
                        "min_prediction": frame[method].min(),
                        "max_prediction": frame[method].max(),
                    }
                )
    # A descriptive workload check for the immediately adjacent range.
    extension = group[group.distance.gt(0) & group.distance.le(0.25)]
    burden = [
        {"group": key, **describe(g)}
        for key, g in [
            ("all", extension),
            ("already_recommended", extension[extension.recommend == 1]),
            ("no_recommendation", extension[extension.recommend == 0]),
        ]
    ]
    table("threshold_contrasts.csv", pd.concat(contrasts, ignore_index=True), write)
    table("followup_counts.csv", counts, write)
    table("held_accuracy.csv", accuracy, write)
    table("extension_workload.csv", burden, write)
    t = pd.concat(contrasts)
    print(
        t.query("measure in ['recommend','fracture','fracture_primary_3000']")[
            ["window", "measure", "jump", "lower", "upper"]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(
        pd.DataFrame(accuracy)
        .query("window=='primary'")
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    score(a.cache, a.write)
