"""Refit the original trial regressions after excluding the drug being forecast."""

import argparse
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import hip_features as scores
    from hip_features import FRACTURES, HERE, P, publish, read, stamp

require_local(scores)
with local_imports():
    sys.path.insert(0, str(FRACTURES))
    import forecast as fc
    import original
    import stability
    import trials
for module in (trials, fc, stability, original):
    if Path(module.__file__).resolve().parent != FRACTURES:
        raise ValueError("Wrong fracture study")
if stability.predict is not fc.predict or fc.HERE != FRACTURES:
    raise ValueError("Solver mismatch")

MAIN = "hip_" + scores.MAIN
HEAD = "vertebral"
BASIC = [
    "no_effect",
    "training_mean",
    "class",
    "hip_change",
    "hip_class",
    "chemistry",
    "hip_chemistry",
]
BENCH = [
    *BASIC,
    *[
        pre + key
        for key in [
            "v17",
            "separate",
            "empirical",
            "direct",
            "joint_generated",
            "joint_direct",
            "joint_projected",
            "formation_generated",
            "breakdown_generated",
            "adjusted_generated",
            "uncached_generated",
            "odd_generated",
            "even_generated",
        ]
        for pre in ["", "hip_"]
    ],
]
OUTPUTS = [
    "development",
    "differences",
    "forecasts",
    "coefficients",
    "external",
    "followup",
    "treatments",
    "sensitivity",
    "dose",
]
INPUTS = [
    scores.LOCK,
    HERE / "hip_evaluate.py",
    *[
        FRACTURES / n
        for n in [
            "trials.py",
            "stability.py",
            "forecast.py",
            "original.py",
            "original.csv",
            "regimens.csv",
            "model_forecast.csv",
            "model_evaluation.csv",
            "denominators.csv",
            "validation_inputs.csv",
            "markers.csv",
        ]
    ],
]


def data(folder):
    d, markers = trials.development(folder)
    held = trials.held(folder)
    trials.save("markers", markers, False)
    trials.save("validation_inputs", held, False)
    kernel = fc.chemistry()
    np.testing.assert_allclose(kernel.to_numpy(), scores.chemistry(), rtol=0, atol=0)
    old = fc.molecular()["full"]
    dev = d[d.drug.isin(kernel.index)].copy()
    ext = held[held.drug.isin(kernel.index)].copy()
    if (
        not kernel.index.equals(old.index)
        or len(ext) != 4
        or len(dev) != 51
        or dev.drug.nunique() != 9
        or set(ext.drug) & set(dev.drug) != {"zoledronic acid"}
    ):
        raise ValueError("Wrong clinical panel")
    return dev, ext, kernel, old


def coefficients(train, test, features, method=scores.MAIN):
    """Independent three-column calculation of the sign and scale for each fold."""
    w = fc.weights(train)
    v = features.loc[train.drug, method].to_numpy()
    mu = np.average(v, weights=w)
    sd = np.sqrt(np.average((v - mu) ** 2, weights=w))
    if sd < 1e-12:
        raise ValueError("No variation")

    def matrix(d):
        return np.column_stack(
            (
                np.ones(len(d)),
                d.bmd,
                (features.loc[d.drug, method].to_numpy() - mu) / sd,
            )
        )

    x = matrix(train)
    beta = np.linalg.solve(
        (x.T * w) @ x + np.diag([0, 0, 2]), (x.T * w) @ np.log(train.ratio)
    )
    return {
        "mean": mu,
        "sd": sd,
        "intercept": beta[0],
        "hip": beta[1],
        "signal": beta[2],
    }, matrix(test) @ beta


def development(dev, kernel, features):
    metrics = []
    pairs = []
    predictions = []
    coefficients_by_fold = []
    for e in trials.PANELS:
        source = dev[dev.endpoint == e]
        checks = list(fc.subsets(source))
        if e == HEAD:
            checks.extend(
                ("remove_" + drug, source[source.drug != drug])
                for drug in sorted(source.drug.unique())
            )
        for design, t in checks:
            w = fc.validate(t, design, kernel, features)
            m = fc.metrics(t, w).assign(endpoint=e, design=design)
            m["mse"] = m.rmse**2
            if design == "primary":
                common = stability.ordering(t, kernel, features)
                m = m.merge(common, on="model", validate="1:1")
                for key in [MAIN, "hip_change", scores.MAIN]:
                    pairs.append(fc.paired(t, w, key).assign(endpoint=e, design=design))
                for u, v in fc.indices(t, design):
                    coeff, y = coefficients(u, v, features)
                    np.testing.assert_allclose(
                        y, w.loc[v.index, MAIN], atol=1e-11, rtol=0
                    )
                    coefficients_by_fold.append(
                        dict(
                            endpoint=e,
                            test=v.drug.iloc[0],
                            training=u.drug.nunique(),
                            **coeff,
                        )
                    )
            metrics.append(m)
            if design in ("primary", "class_out", "curve_0.5", "curve_0.75"):
                if not t.index.equals(w.index):
                    raise ValueError("Misaligned patients")
                details = t[
                    [
                        "trial",
                        "drug",
                        "group",
                        "endpoint",
                        "bmd",
                        "ratio",
                        "table",
                        "err",
                    ]
                ].copy()
                details = details.assign(design=design, train_drugs=w.train_drugs)
                pred = np.exp(w.drop(columns="train_drugs"))
                predictions.append(pd.concat([details, pred], axis=1))
    return [
        pd.concat(items, ignore_index=True) for items in (metrics, pairs, predictions)
    ] + [pd.DataFrame(coefficients_by_fold)]


def grade_ext(t, pred):
    w = np.log(pred).sub(np.log(t.odds_ratio), axis=0)
    return pd.DataFrame(
        {
            "model": w.columns,
            "n_drugs": len(t),
            "mae": w.abs().mean().values,
            "bias": w.mean().values,
            "rmse": np.sqrt(w.pow(2).mean().values),
        }
    )


def sensitivity(t, pred):
    """Reuse the original denominator checks and show the unpooled active arms."""
    if (
        len(t) != 4
        or t.index.tolist() != pred.index.tolist()
        or t.odds_ratio.isna().sum() != 1
        or t.odds_ratio.isna().idxmax() != "Reginster-2001"
    ):
        raise ValueError("Unexpected missing follow-up")
    variants = []
    known = t.dropna(subset=["odds_ratio"])

    def record(name, obs):
        variants.append(grade_ext(obs, pred.loc[obs.index]).assign(scope=name))

    record("all", known)
    record("new", known[~known.repeat])
    record("drop_rounded", known.drop("McCloskey-2004"))
    for n in (194, 195, 196, 197):
        rates = known.copy()
        rates.loc["Watts-1990", "odds_ratio"] = original.counts(8, n, 17, 183)
        record(f"etidronate_{n}_183", rates)
    rates = known.copy()
    rates.loc["McCloskey-2004", "odds_ratio"] = original.counts(33, 292, 63, 301)
    record("clodronate_randomized_no_extra_cases", rates)
    arm = original.observations()[1]
    arm = arm[arm.trial.eq("Reginster-2001")]
    if len(arm) != 2:
        raise ValueError("Two doses expected")
    estimates = []
    for r in arm.itertuples():
        q = pred.loc[r.trial]
        estimates.append(
            pd.DataFrame(
                {
                    "trial": r.trial,
                    "dose": r.level,
                    "model": q.index,
                    "ratio": r.odds_ratio,
                    "prediction": q.values,
                    "absolute": np.abs(np.log(q.values / r.odds_ratio)),
                }
            )
        )
        record("include_" + r.level, t.fillna({"odds_ratio": r.odds_ratio}))
    return pd.concat(variants, ignore_index=True), pd.concat(
        estimates, ignore_index=True
    )


def followup(dev, inputs, kernel, features):
    d = dev[dev.endpoint.eq(HEAD)]
    w = fc.external(d, inputs, kernel, features)
    obs = original.observations()[0]
    both = w.merge(
        obs[["trial", "measure", "months", "density", "odds_ratio"]],
        on="trial",
        validate="1:1",
    ).set_index("trial")
    both["repeat"] = both.drug.isin(d.drug)
    if set(both.index[both.repeat]) != {"Reid-2018"} or set(
        both.index[both.extrapolated]
    ) != {"Reginster-2001"}:
        raise ValueError("New or extrapolated drug")
    columns = [*BASIC, *[pre + k for k in features for pre in ["", "hip_"]]]
    if not np.isfinite(both[columns]).all().all() or both[columns].min().min() <= 0:
        raise ValueError("Expected odds")
    sensitivity_table, doses = sensitivity(both, both[columns])
    ext = both.reset_index()
    errors = []
    for name, row in both.dropna(subset=["odds_ratio"]).iterrows():
        y = row[columns].astype(float)
        errors.append(
            pd.DataFrame(
                {
                    "trial": name,
                    "drug": row.drug,
                    "model": columns,
                    "ratio": row.odds_ratio,
                    "prediction": y.values,
                    "absolute": np.abs(np.log(y.values / row.odds_ratio)),
                    "repeat": row["repeat"],
                }
            )
        )
    return ext, pd.concat(errors, ignore_index=True), sensitivity_table, doses


def by_drug(pred):
    t = pred[pred.design.eq("primary")]
    out = []
    for name in BENCH:
        z = np.log(t[name] / t.ratio)
        out.append(
            t[["endpoint", "drug"]]
            .assign(error=z.abs(), signed=z)
            .groupby(["endpoint", "drug"])
            .mean()
            .reset_index()
            .assign(model=name)
        )
    return pd.concat(out, ignore_index=True)


def confirm(m, ext, sensitivity_table):
    """Require the previous study and its denominator variants to replay."""
    old = read(FRACTURES / "model_evaluation.csv")
    old = old[old.layer.eq("full")].set_index(
        ["endpoint", "design", "model"], verify_integrity=True
    )
    new = m.set_index(["endpoint", "design", "model"], verify_integrity=True).loc[
        old.index
    ]
    for name in old.columns.difference(["layer", "worst_trial"]):
        np.testing.assert_allclose(
            new[name], old[name], rtol=6e-8, atol=1e-8, err_msg=name
        )
    if not old.worst_trial.equals(new.worst_trial):
        raise ValueError("Old error details changed")
    earlier = original.load()["model"].set_index("trial")
    cols = [
        "no_effect",
        "training_mean",
        "class",
        "hip_change",
        "hip_class",
        *[
            p + k
            for k in ("chemistry", "v17", "direct", "empirical", "separate")
            for p in ("", "hip_")
        ],
    ]
    np.testing.assert_allclose(
        ext.set_index("trial").loc[earlier.index, cols],
        earlier[cols],
        rtol=6e-8,
        atol=1e-8,
    )
    old = (
        read(FRACTURES / "denominators.csv")
        .set_index("source")
        .rename(index={"reported_proportions": "all"})
    )
    col = ["hip_change", "hip_v17", "hip_separate", "direct", "hip_chemistry"]
    view = sensitivity_table.pivot(index="scope", columns="model", values="mae")
    np.testing.assert_allclose(old[col], view.loc[old.index, col], rtol=0, atol=1e-7)


def evaluate(source, features):
    dev, ext, kernel, old = data(source)
    combined = old.join(features, how="left", validate="1:1")
    if (
        len(combined) != 12
        or not np.isfinite(combined).all().all()
        or set(features.index) != set(old.index)
    ):
        raise ValueError("Incomplete molecular features")
    with patch.object(fc, "AXES", list(combined)):
        m, turns, pred, coef = development(dev, kernel, combined)
        other, detail, sens, arm = followup(dev, ext, kernel, combined)
    confirm(m, other, sens)
    return [m, turns, pred, coef, other, detail, by_drug(pred), sens, arm]


def receipt():
    return {
        str(p.relative_to(HERE.parent)): stamp(p)
        for p in [*INPUTS, *[P / (k + ".csv.gz") for k in OUTPUTS]]
    }


def run(source, check):
    tables = evaluate(source, scores.frozen())
    for key, t in zip(OUTPUTS, tables, strict=True):
        publish(P / (key + ".csv.gz"), t, check)
    publish(P / "evaluation.json", receipt(), check)
    u = (
        tables[0]
        .query("design=='primary' and endpoint=='vertebral'")
        .set_index("model")
    )
    print(
        u.loc[BENCH, ["drugs", "mae", "concordance", "pair_concordance"]]
        .sort_values("mae")
        .to_string()
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--check", action="store_true")
    run(**vars(cli.parse_args()))
