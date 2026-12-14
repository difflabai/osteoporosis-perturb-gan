"""Compare femoral-neck density for the two predeclared prescription contrasts."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import ExtraTreesClassifier, ExtraTreesRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from survey import COMEDS, HERE, get_cohort

BASIC = ["age", "female", "BMXBMI"]
EXTRA = [
    "BMXHT",
    "BMXWT",
    "log_days",
    "rx_count",
    "INDFMPIR",
    "LBXSCR",
    "DIQ010",
    "MCQ160A",
    "MCQ160B",
    "MCQ160C",
    "MCQ160D",
    "MCQ160E",
    "MCQ160F",
    "MCQ220",
    "OSQ010A",
    "OSQ010B",
    "OSQ010C",
    "OSQ060",
    *COMEDS,
]
CAT = ["cycle", "RIDRETH1", "education", "smoke"]
SEED = 20261212


def encoder(simple=False):
    return ColumnTransformer(
        [
            (
                "numeric",
                make_pipeline(
                    SimpleImputer(strategy="median", add_indicator=True),
                    StandardScaler(),
                ),
                BASIC if simple else BASIC + EXTRA,
            ),
            (
                "group",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                ["cycle"] if simple else CAT,
            ),
        ],
        verbose_feature_names_out=False,
    )


def weighted_mean(x, w):
    return np.average(x, weights=w)


def ess(w):
    return w.sum() ** 2 / np.sum(w**2)


def summary(frame, design, name, beta, influence):
    """Survey sandwich for fixed score contributions, centered within each sampling stratum."""
    assert np.isclose(influence.sum(), 0.0, atol=1e-7)
    total = pd.Series(influence, index=frame.cluster).groupby(level=0).sum()
    z = design.assign(total=total.reindex(design.index, fill_value=0.0))
    groups = z.groupby("stratum").total
    sizes = groups.size()
    assert sizes.min() >= 2
    se = np.sqrt((sizes * groups.var(ddof=1)).sum())
    dof = len(design) - len(sizes)
    half = t.ppf(0.975, dof) * se
    return {
        "model": name,
        "contrast": beta,
        "se": se,
        "df": dof,
        "lower": beta - half,
        "upper": beta + half,
    }


def adjusted(frame, design, arm, y, w):
    """Weighted linear regression with missing BMI replaced by its sample median."""
    x = encoder(simple=True).fit_transform(frame)
    x = np.column_stack([arm, np.ones(len(y)), x])
    inv = np.linalg.pinv(x.T @ (w[:, None] * x))
    coef = inv @ (x.T @ (w * y))
    return summary(
        frame, design, "age_sex_bmi_cycle", coef[0], (x @ inv[0]) * w * (y - x @ coef)
    )


def oof(frame, target, w, binary=False, include_arm=False):
    # No one in the held sampling unit contributes to the encoder, models or scaling.
    score = np.zeros((len(frame), 3))
    count = np.zeros(len(frame), dtype=int)
    for train, test in GroupKFold(5).split(frame, groups=frame.cluster):
        assert set(frame.cluster.iloc[train]).isdisjoint(frame.cluster.iloc[test])
        count[test] += 1
        ww = w[train] / w[train].mean()
        score[test, 0] = weighted_mean(target[train], ww)
        for simple in [True, False]:
            enc = encoder(simple)
            x = enc.fit_transform(frame.iloc[train])
            xt = enc.transform(frame.iloc[test])
            if include_arm:
                arm = frame.arm.eq("LOSARTAN").to_numpy(dtype=float)
                x = np.column_stack([x, arm[train]])
                xt = np.column_stack([xt, arm[test]])
            pars = {
                "n_estimators": 300,
                "min_samples_leaf": 15,
                "max_features": 0.7,
                "random_state": SEED,
                "n_jobs": 1,
            }
            if binary:
                lr = LogisticRegression(C=1.0, max_iter=1000)
                tree = ExtraTreesClassifier(**pars)
            else:
                lr = Ridge(alpha=1.0)
                tree = ExtraTreesRegressor(**pars)
            preds = []
            for model in [lr] if simple else [lr, tree]:
                model.fit(x, target[train], sample_weight=ww)
                pred = model.predict_proba(xt)[:, 1] if binary else model.predict(xt)
                preds.append(pred)
            score[test, 1 if simple else 2] = np.mean(preds, axis=0)
    assert (count == 1).all() and np.isfinite(score).all()
    return score


def standardized(frame, g, w, p):
    """Describe covariate differences with and without overlap weights. Never fit on outcomes."""
    enc = encoder()
    x = enc.fit_transform(frame)
    rows = []
    for k, v in enumerate(enc.get_feature_names_out()):
        col = x[:, k]
        a, b = g * w, (1 - g) * w

        def var(weight, col=col):
            return weighted_mean((col - weighted_mean(col, weight)) ** 2, weight)

        sd = np.sqrt((var(a) + var(b)) / 2)
        if sd < 1e-10:
            continue
        rows.append(
            {
                "feature": v,
                "raw_smd": (weighted_mean(col, a) - weighted_mean(col, b)) / sd,
                "overlap_smd": (
                    weighted_mean(col, a * (1 - p)) - weighted_mean(col, b * p)
                )
                / sd,
            }
        )
    return rows


def compare(eligible, design, correct=False):
    sample = eligible.loc[eligible.BMD.notna()]
    if sample.arm.nunique() != 2 or sample.arm.value_counts().min() < 30:
        raise ValueError("Fewer than 30 measurements in an arm")
    y = sample.BMD.to_numpy()
    g = sample.arm.eq("LOSARTAN").to_numpy(dtype=int)
    survey = eligible.weight.to_numpy()
    w = sample.weight.to_numpy().copy()
    if correct:
        obs = eligible.BMD.notna().to_numpy(dtype=int)
        prob = oof(eligible, obs, survey, binary=True, include_arm=True)[:, 2]
        w = w / np.clip(prob[obs.astype(bool)], 0.1, 1.0)
    w = w / w.mean()
    ehat = oof(sample, g, w, binary=True)
    mhat = oof(sample, y, w)
    p = ehat[:, 2]
    influence = w * (g - p)
    beta = (influence @ (y - mhat[:, 2])) / (influence @ (g - p))
    psi = influence * (y - mhat[:, 2] - beta * (g - p)) / (influence @ (g - p))
    m1 = weighted_mean(y, w * g)
    m0 = weighted_mean(y, w * (1 - g))
    raw = w * g * (y - m1) / np.sum(w * g) - w * (1 - g) * (y - m0) / np.sum(
        w * (1 - g)
    )
    est = [
        summary(sample, design, "unadjusted", m1 - m0, raw),
        adjusted(sample, design, g, y, w),
        summary(sample, design, "cross_fitted", beta, psi),
    ]
    metrics = []
    for j, label in enumerate(("training_mean", "age_sex_bmi_cycle", "cross_fitted")):
        metrics.append(
            {
                "model": label,
                "rmse": np.sqrt(weighted_mean((mhat[:, j] - y) ** 2, w)),
                "brier": weighted_mean((ehat[:, j] - g) ** 2, w),
            }
        )
    arms = []
    for flag in (1, 0):
        idx = g == flag
        ow = w[idx] * ((1 - p[idx]) if flag else p[idx])
        name = sample.arm.to_numpy()[idx][0]
        arms.append(
            {
                "arm": name,
                "eligible": int(eligible.arm.eq(name).sum()),
                "measured": int(idx.sum()),
                "observed_mean": weighted_mean(y[idx], w[idx]),
                "survey_ess": ess(w[idx]),
                "overlap_ess": ess(ow),
                "p_below_0.05_or_above_0.95": weighted_mean(
                    (p[idx] < 0.05) | (p[idx] > 0.95), w[idx]
                ),
            }
        )
    return {
        "estimates": est,
        "prediction": metrics,
        "arms": arms,
        "balance": standardized(sample, g, w, p),
    }


def tables(cache):
    frame, design = get_cohort(cache)
    out = {}
    for ref in ("LISINOPRIL", "OTHER_ARB"):
        pair = frame.loc[frame.arm.isin(["LOSARTAN", ref])]
        for key, subset in [
            ("all", pair),
            ("early", pair.loc[pair.cycle.isin(list("DEF"))]),
            ("late", pair.loc[pair.cycle.isin(list("HJ"))]),
            ("no_thiazide", pair.loc[pair.thiazide == 0]),
            ("three_years", pair.loc[pair.log_days >= np.log(1095)]),
            ("scan_weights", pair),
        ]:
            stats = compare(subset, design, correct=key == "scan_weights")
            for table, rows in stats.items():
                if table == "balance" and key != "all":
                    continue
                out.setdefault(table, []).extend(
                    {"comparator": ref, "sample": key, **r} for r in rows
                )
    return {k: pd.DataFrame(v) for k, v in out.items()}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cache", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for name, df in tables(args.cache).items():
        dest = HERE / (name + ".csv")
        if args.write:
            df.to_csv(dest, index=False, float_format="%.10g")
        else:
            pd.testing.assert_frame_equal(df, pd.read_csv(dest), rtol=1e-6, atol=1e-7)
        print(name, len(df), "rows")
