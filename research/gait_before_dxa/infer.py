"""Freeze a pre-scan score for each observable profile and a profile for each woman."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort_data import CUT, FEATURES, GRID, french, store, training, us
from fit_gait import load_formulation, weights
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import OneHotEncoder

LEVELS = [4, 3, 4]
STEPS = [750, 1500, 3000]


def profile(x):
    a = np.asarray(x, int)
    if not ((a >= 1) & (a <= LEVELS)).all():
        raise ValueError("Out-of-range profile")
    return np.ravel_multi_index((a - 1).T, LEVELS)


def allocate(scores, k):
    s = np.round(np.asarray(scores, float), 11)
    edge = np.partition(s, -k)[-k]
    high = s > edge
    ties = s == edge
    return high + ties * ((k - high.sum()) / ties.sum())


def density_readout(a, draw):
    z = (GRID.to_numpy() - a["mean"][:3]) / a["sd"][:3]
    y = draw[:, 3].astype(float) * a["sd"][3] + a["mean"][3]
    rows = []
    for v in z:
        distance = np.sum((draw[:, :3].astype(float) - v) ** 2, axis=1)
        w = allocate(-distance, 128) / 128
        rows.append([w @ (y <= CUT), w @ y])
    return np.array(rows)


def profile_mass(a, draw):
    orig = draw.astype(float) * a["sd"] + a["mean"]
    cells = profile(np.clip(np.rint(orig), 1, LEVELS))
    count = np.bincount(cells, minlength=len(GRID)) + 0.5
    return count / count.sum()


def hip_risk(case, noncase, prior):
    return prior * case / (prior * case + (1 - prior) * noncase)


def baselines(out, task, x, y):
    event = y <= CUT if task == "density" else y.astype(bool)
    idx = profile(x)
    n = np.bincount(idx, minlength=len(GRID))
    hit = np.bincount(idx, weights=event, minlength=len(GRID))
    out[f"{task}_cell"] = (hit + 8 * event.mean()) / (n + 8)
    for cols, name in [(3, "logistic"), (2, "no_gait")]:
        enc = OneHotEncoder(
            categories=[np.arange(1, n + 1) for n in LEVELS[:cols]], sparse_output=False
        )
        train = enc.fit_transform(x[:, :cols])
        target = enc.transform(GRID.to_numpy()[:, :cols])
        out[f"{task}_{name}"] = (
            LogisticRegression(C=1, max_iter=1500)
            .fit(train, event)
            .predict_proba(target)[:, 1]
        )
        if task == "density" and cols == 3:
            out["density_ridge_mean"] = Ridge(alpha=1).fit(train, y).predict(target)


def forecasts(cache, write):
    spec = load_formulation()
    data = training(cache)
    out = GRID.copy()
    out.insert(0, "profile", profile(GRID))
    out["uniform"] = 0
    out["age"] = out.age_band
    out["lean"] = -out.bmi_band
    out["slow"] = -out.gait_band
    out["points"] = out.age_band - out.bmi_band - out.gait_band
    u = data["density"][0]
    f = french(cache, "development", True)
    baselines(out, "density", u[:, :3], u[:, 3])
    baselines(out, "hip", f[FEATURES].to_numpy(), f.fracture.to_numpy())
    for v in spec["variants"]:
        for step in STEPS:
            densities = []
            risks = []
            for seed in spec["seeds"]:
                masses = {}
                for group in ("density", "case", "noncase"):
                    with np.load(weights(group, v, seed)) as a:
                        assert a["input_sha256"].item() == data[group][2]
                        np.testing.assert_array_equal(a["train_ids"], data[group][1])
                        draw = a[f"draws_{step}"]
                        if group == "density":
                            densities.append(density_readout(a, draw))
                        else:
                            masses[group] = profile_mass(a, draw)
                risks.append(
                    hip_risk(masses["case"], masses["noncase"], f.fracture.mean())
                )
            prob, mean = np.mean(densities, axis=0).T
            out[f"density_{v}_{step}"] = prob
            out[f"density_{v}_{step}_mean"] = mean
            out[f"hip_{v}_{step}"] = np.mean(risks, axis=0)
    store(out, "profile_forecasts.csv", write)
    rows = []
    fr = french(cache, "all")
    held = french(cache, "evaluation")
    for cohort, d in [("us_phase2", us(cache, 2).query("available")), ("france", fr)]:
        rows.append(
            pd.DataFrame(
                {
                    "cohort": cohort,
                    "id": d.index,
                    "profile": profile(d[FEATURES]),
                    "evaluation": d.index.isin(held.index)
                    if cohort == "france"
                    else True,
                }
            )
        )
    store(pd.concat(rows), "individual_forecasts.csv", write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    forecasts(args.cache, args.write)
