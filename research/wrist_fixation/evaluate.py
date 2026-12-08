"""Compare the frozen patient forecasts, policy values and actual assigned outcomes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import ARMS, HERE, cohort
from forecast import save

EARLY = "6w_mhqfin"
LATE = "12_mhqfin"
GRIP = "6w_grip_pct"
METHODS = ["arm_mean", "regression", "gan_3000"]


def bootstrap_indices(arms):
    rng = np.random.default_rng(221251)
    groups = [np.flatnonzero(arms == a) for a in np.unique(arms)]
    return np.hstack(
        [rng.choice(g, size=(10000, len(g)), replace=True) for g in groups]
    )


def interval(draws):
    return np.quantile(draws, [0.025, 0.975]).tolist()


def policies(held, forecast, choices):
    d = held.dropna(subset=[EARLY])
    people = d.studyid
    assigned = d.arm.to_numpy()
    y = d[EARLY].to_numpy()
    row = np.arange(len(d))
    bootstrap = bootstrap_indices(assigned)
    prob = np.bincount(assigned, minlength=4)[assigned] / len(d)
    regression = (
        forecast.pivot(index="studyid", columns="candidate", values="regression")
        .loc[people, list(ARMS)]
        .to_numpy()
    )
    residuals = y - regression[row, assigned - 1]
    values = []
    for method in METHODS:
        choice = choices.loc[people, method].to_numpy()
        corrections = (choice == assigned) / prob
        adjusted = regression[row, choice - 1] + corrections * residuals
        unadjusted = corrections * y
        if method == "arm_mean":
            fixed = adjusted
            fixed_unadjusted = unadjusted
        difference = adjusted - fixed
        raw_difference = unadjusted - fixed_unadjusted
        values.append(
            [
                method,
                len(y),
                (choice == assigned).sum(),
                *[(choices[method] == a).sum() for a in ARMS],
                adjusted.mean(),
                *interval(adjusted[bootstrap].mean(axis=1)),
                difference.mean(),
                *interval(difference[bootstrap].mean(axis=1)),
                unadjusted.mean(),
                raw_difference.mean(),
                *interval(raw_difference[bootstrap].mean(axis=1)),
            ]
        )
    return pd.DataFrame(
        values,
        columns=[
            "method",
            "scored",
            "matched_scored",
            *ARMS.values(),
            "value",
            "lo",
            "hi",
            "gain",
            "gain_lo",
            "gain_hi",
            "unadjusted_value",
            "unadjusted_gain",
            "unadjusted_gain_lo",
            "unadjusted_gain_hi",
        ],
    )


def prediction_errors(held, forecast):
    d = (
        held[["studyid", EARLY]]
        .merge(forecast.query("arm == candidate"), on="studyid", validate="one_to_one")
        .dropna(subset=[EARLY])
    )
    bootstrap = bootstrap_indices(d.arm.to_numpy())
    methods = METHODS + ["gan_750", "gan_1500", "gan_fresh"]
    err = {m: (d[m] - d[EARLY]).abs().to_numpy() for m in methods}
    rows = []
    for m in methods:
        deltas = []
        for comparator in ("arm_mean", "regression"):
            paired = err[m] - err[comparator]
            deltas.extend([paired.mean(), *interval(paired[bootstrap].mean(axis=1))])
        rows.append(
            [
                m,
                len(d),
                err[m].mean(),
                *interval(err[m][bootstrap].mean(axis=1)),
                *deltas,
            ]
        )
    return pd.DataFrame(
        rows,
        columns=[
            "method",
            "scored",
            "mae",
            "lo",
            "hi",
            "vs_mean",
            "vs_mean_lo",
            "vs_mean_hi",
            "vs_regression",
            "vs_regression_lo",
            "vs_regression_hi",
        ],
    )


def outcomes(held):
    means, effects = [], []
    for variable in [EARLY, GRIP, LATE]:
        groups = {}
        for arm, patients in held.groupby("arm"):
            y = patients[variable].dropna().to_numpy()
            means.append([variable, ARMS[arm], len(patients), len(y), y.mean()])
            groups[arm] = y
        for other in [2, 3]:
            x, y = groups[1], groups[other]
            rng = np.random.default_rng(221251)
            diff = rng.choice(x, (10000, len(x))).mean(axis=1) - rng.choice(
                y, (10000, len(y))
            ).mean(axis=1)
            effects.append(
                [variable, ARMS[other], x.mean() - y.mean(), *interval(diff)]
            )
    return (
        pd.DataFrame(means, columns=["measure", "arm", "eligible", "observed", "mean"]),
        pd.DataFrame(
            effects,
            columns=["measure", "comparator_to_plate", "plate_minus_other", "lo", "hi"],
        ),
    )


def bounds(data, totals, population):
    endpoints = {}
    for a, n in totals.items():
        group = data.loc[data.arm == a, EARLY].dropna()
        assert len(group) <= n and group.between(0, 100).all()
        endpoints[a] = (
            group.sum() / n,
            (group.sum() + 100 * (n - len(group))) / n,
            n - len(group),
        )
    rows = []
    for a in (2, 3):
        plate, other = endpoints[1], endpoints[a]
        rows.append(
            [
                population,
                ARMS[a],
                plate[2],
                other[2],
                plate[0] - other[1],
                plate[1] - other[0],
            ]
        )
    return rows


def evaluate(cache, write):
    held = cohort(cache, "reserved", [EARLY, LATE, GRIP])
    pred = pd.read_csv(HERE / "patient_forecasts.csv")
    choices = pd.read_csv(HERE / "choices.csv").set_index("studyid")
    assert set(choices.index) == set(held.studyid)
    value = policies(held, pred, choices)
    errors = prediction_errors(held, pred)
    save("policy_values", value, write)
    save("errors", errors, write)
    arm_means, contrasts = outcomes(held)
    save("outcomes", arm_means, write)
    save("plate_contrasts", contrasts, write)
    whole = pd.concat([cohort(cache, "development", [EARLY]), held], ignore_index=True)
    missing = bounds(held, held.arm.value_counts().to_dict(), "reserved") + bounds(
        whole, {1: 65, 2: 64, 3: 58}, "all_randomized"
    )
    save(
        "missing_bounds",
        pd.DataFrame(
            missing,
            columns=[
                "population",
                "comparator_to_plate",
                "missing_plate",
                "missing_other",
                "lower",
                "upper",
            ],
        ),
        write,
    )
    e = errors.set_index("method").loc["gan_3000"]
    v = value.set_index("method").loc["gan_3000"]
    save(
        "decision",
        pd.DataFrame(
            [
                {
                    "mae_gain_vs_mean": -e.vs_mean,
                    "mae_gain_vs_regression": -e.vs_regression,
                    "policy_gain": v.gain,
                    "gain_lower": v.gain_lo,
                    "advance": e.vs_mean <= -2
                    and e.vs_regression <= -2
                    and v.gain >= 8
                    and v.gain_lo > 0,
                }
            ]
        ),
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
