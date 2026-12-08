"""Produce cross-fitted arm probabilities and offers using baseline information alone."""

import argparse
import hashlib
from contextlib import contextmanager

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sources import ARMS, FEATURES, HERE, table

STEPS = (750, 1500, 3000)
THRESHOLDS = (0.0, 0.10, 0.20)


def design(x, arms):
    contrasts = np.column_stack([arms == arm for arm in ARMS[1:]]).astype(float)
    interactions = (contrasts[:, :, None] * x[:, None, 2:]).reshape(len(x), -1)
    return np.column_stack((x, contrasts, interactions))


@contextmanager
def saved_fit(name, separate):
    if not separate:
        with np.load(HERE / "weights" / name) as saved:
            yield saved
        return
    merged = {}
    pieces = {step: [] for step in STEPS}
    for arm in ARMS:
        with np.load(HERE / "separate" / "weights" / arm / name) as saved:
            assert str(saved["arm"]) == arm
            for key in ["mean", "sd", "source_sha256", "feature_medians"]:
                if key in merged:
                    np.testing.assert_array_equal(merged[key], saved[key])
                else:
                    merged[key] = saved[key]
            for step in STEPS:
                pieces[step].append(saved[f"standard_draws_{step}"])
    for step, arrays in pieces.items():
        merged[f"standard_draws_{step}"] = np.concatenate(arrays)
    yield merged


def forecast(write, separate=False):
    output = "separate/" if separate else ""
    rows = []
    seed_rows = []
    for fold in range(3):
        src = HERE / f"train_{fold}.csv"
        tr = pd.read_csv(src)
        te = pd.read_csv(HERE / f"input_{fold}.csv")
        assert (
            set(tr.person).isdisjoint(te.person)
            and set(te.fold) == {fold}
            and fold not in set(tr.fold)
        )
        med = tr[FEATURES].median()
        train = tr[FEATURES].fillna(med).to_numpy()
        test = te[FEATURES].fillna(med).to_numpy()
        mean, sd = train.mean(axis=0), train.std(axis=0)
        train = (train - mean) / sd
        test = (test - mean) / sd
        reg = LogisticRegression(C=1, solver="lbfgs", max_iter=2000, tol=1e-10).fit(
            design(train, tr.arm.to_numpy()), tr.documented
        )
        results = {}
        for arm in ARMS:
            results["frequency", 0, arm] = np.repeat(
                tr.loc[tr.arm == arm, "documented"].mean(), len(te)
            )
            results["logistic", 0, arm] = reg.predict_proba(
                design(test, np.repeat(arm, len(te)))
            )[:, 1]
        for model in ["primary", "challenger"]:
            per_seed = {(step, arm): [] for step in STEPS for arm in ARMS}
            for seed in [22, 251]:
                with saved_fit(f"fold{fold}-{model}-{seed}.npz", separate) as f:
                    assert (
                        str(f["source_sha256"])
                        == hashlib.sha256(src.read_bytes()).hexdigest()
                    )
                    np.testing.assert_allclose(f["mean"][:-1], mean)
                    np.testing.assert_allclose(f["sd"][:-1], sd)
                    np.testing.assert_allclose(f["feature_medians"], med)
                    cutoff = (0.5 - f["mean"][-1]) / f["sd"][-1]
                    for step in STEPS:
                        for arm, draws in zip(ARMS, f[f"standard_draws_{step}"]):
                            distances = (
                                (test[:, None, :] - draws[None, :, :-1]) ** 2
                            ).sum(axis=2)
                            ix = np.argsort(distances, axis=1, kind="stable")[
                                :, : len(draws) // 4
                            ]
                            prob = (draws[ix, -1] > cutoff).mean(axis=1)
                            per_seed[step, arm].append(prob)
                            if separate:
                                seed_rows.extend(
                                    (person, fold, model, seed, step, arm, p)
                                    for person, p in zip(te.person, prob)
                                )
            results.update(
                {(model, s, a): np.mean(v, axis=0) for (s, a), v in per_seed.items()}
            )
        for (model, step, arm), values in results.items():
            rows.extend(
                zip(
                    te.person,
                    te.fold,
                    [model] * len(te),
                    [step] * len(te),
                    [arm] * len(te),
                    values,
                )
            )
    forecasts = pd.DataFrame(
        rows, columns=["person", "fold", "method", "updates", "option", "probability"]
    )
    table(forecasts, output + "forecasts.csv", write)
    if separate:
        seed_table = pd.DataFrame(
            seed_rows,
            columns=[
                "person",
                "fold",
                "method",
                "seed",
                "updates",
                "option",
                "probability",
            ],
        )
        table(seed_table, output + "seed_forecasts.csv", write)
    wide = forecasts.pivot(
        index=["person", "fold", "method", "updates"],
        columns="option",
        values="probability",
    ).reset_index()
    wide["advantage"] = wide.adaptability - wide.conventional
    offers = []
    for threshold in THRESHOLDS:
        out = wide[["person", "fold", "method", "updates", "advantage"]].copy()
        out["threshold"] = threshold
        out["offer"] = np.where(
            (out.advantage >= threshold) & (out.advantage > 0),
            "adaptability",
            "conventional",
        )
        offers.append(out)
    table(pd.concat(offers, ignore_index=True), output + "offers.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--separate", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.write, a.separate)
