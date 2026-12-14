"""Country transfer of the fixed clinical and genetic predictors. No individual results exported."""

import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import KFold, StratifiedKFold

from source import BASE, GENES, SEED, response_weights

GROUP = "GROUP"
MAIN = "clinical_genes"
WEIGHTED = ("direct", "conditional", "separate")
BASELINES = ["prevalence", "clinical", MAIN]
ALLELE_MODELS = [f"only_{g}" for g in GENES]
ABLATIONS = [f"omit_{g}" for g in GENES] + ["omit_BMDL1"]
CLASS_MODELS = BASELINES + [
    "genes",
    "fdps_recessive",
    "abstract_score",
    "results_score",
    "categorical",
    "forest",
    *ALLELE_MODELS,
    *WEIGHTED,
    *ABLATIONS,
]
MEASURED = ["mean", "clinical", MAIN, "genes", "fdps_recessive", "omit_BMDL1"]
SOURCE = ["BY", "LT"]
CONTINUOUS = ["lumbar", "femoral", "BMDL2", "BMDF2"]
CS = (0.01, 0.1, 1.0)
ALPHAS = (100.0, 10.0, 1.0)


def priors():
    df = response_weights().pivot(index="gene", columns="method", values="weight")
    return {m: df[m].to_dict() for m in WEIGHTED}


def panel(d, method, target):
    clinical = BASE.copy()
    if target in ("femoral", "BMDF2"):
        clinical[-1] = "BMDF1"
    core = d[clinical].astype(float)
    genes = d[GENES].astype(float)
    if method == "clinical":
        return core
    if method == "genes":
        return genes
    if method.startswith("only_"):
        return genes[[method.removeprefix("only_")]]
    if method == "fdps_recessive":
        return genes[["FDPS"]].eq(2).astype(float)
    if method in ["abstract_score", "results_score"]:
        events = genes[["SOST", "PTH", "FDPS"]].eq(2).sum(axis=1)
        additional = (
            (genes.GGPS1 >= 1) if method == "abstract_score" else (genes.GGPS1 <= 1)
        )
        return (events + additional).to_frame("risk_count").astype(float)
    if method == "categorical":
        # Two indicators plus the implicit reference. Leave missing cells missing until fit.
        levels = [
            genes.eq(j).astype(float).mask(genes.isna()).add_suffix("_" + str(j))
            for j in [1, 2]
        ]
        return pd.concat([core, *levels], axis=1)
    combined = pd.concat([core, genes], axis=1)
    if method in ABLATIONS:
        drop = method.removeprefix("omit_")
        return combined.drop(columns=[clinical[-1] if drop == "BMDL1" else drop])
    if method not in [MAIN, "forest", *WEIGHTED]:
        raise KeyError(method)
    return combined


@dataclass
class Scale:
    median: np.ndarray
    center: np.ndarray
    sd: np.ndarray
    weight: np.ndarray

    @classmethod
    def fit(cls, values, names, prior):
        medians = np.nanmedian(values, axis=0)
        assert np.isfinite(medians).all()
        x = np.where(np.isnan(values), medians, values)
        center = x.mean(0)
        sd = x.std(0)
        weight = np.asarray([prior.get(n, 1.0) for n in names])
        # A constant training feature carries no fitted slope.
        return cls(medians, center, np.where(sd > 1e-10, sd, 1.0), weight)

    def transform(self, x):
        v = (
            (np.where(np.isnan(x), self.median, x) - self.center)
            / self.sd
            * self.weight
        )
        assert np.isfinite(v).all()
        return v


def train_model(x, y, method, binary, penalty):
    if method == "forest":
        assert binary
        est = RandomForestClassifier(
            n_estimators=300,
            max_features="sqrt",
            min_samples_leaf=6,
            random_state=SEED,
            n_jobs=1,
        )
    elif binary:
        est = LogisticRegression(C=penalty, max_iter=2000, tol=1e-10, solver="lbfgs")
    else:
        est = Ridge(alpha=penalty, solver="cholesky")
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        try:
            est.fit(x, y)
        except ConvergenceWarning:
            if not binary or method == "forest":
                raise
            # Same penalized objective. Avoid line-search failures on bootstrap samples.
            est = LogisticRegression(
                C=penalty, max_iter=2000, tol=1e-9, solver="newton-cholesky"
            )
            est.fit(x, y)
    if binary and method != "forest":
        assert est.n_iter_[0] < 2000
    return est


def apply(model, x, binary):
    return model.predict_proba(x)[:, 1] if binary else model.predict(x)


def tune(x, y, names, prior, method, binary):
    options = CS if binary else ALPHAS
    splitter = StratifiedKFold if binary else KFold
    loss = np.zeros(len(options))
    for a, b in splitter(4, shuffle=True, random_state=SEED).split(x, y):
        scale = Scale.fit(x[a], names, prior)
        train = scale.transform(x[a])
        test = scale.transform(x[b])
        for j, reg in enumerate(options):
            est = train_model(train, y[a], method, binary, reg)
            loss[j] += np.square(apply(est, test, binary) - y[b]).sum()
    return options[np.flatnonzero(loss <= loss.min() + 1e-10)[0]]


def estimate(d, target, method, training, held, weights):
    assert (
        len(training) > 0 and len(held) > 0 and not np.intersect1d(training, held).size
    )
    assert len(training) == len(set(training)) and len(held) == len(set(held))
    binary = target == GROUP
    y = d[target].to_numpy()[training]
    assert np.isfinite(y).all()
    if method in ("mean", "prevalence"):
        return np.full(len(held), y.mean()), [
            {"feature": "intercept", "coefficient": y.mean()}
        ]
    prior = weights.get(method, {})
    frame = panel(d, method, target)
    forbidden = [
        "NATION",
        "GROUP",
        "FRACT",
        "BMDL2",
        "BMDF2",
        "DELTAL",
        "DELTAF",
        "PERYR",
        "PERIOD",
        "TRENDL",
        "lumbar",
        "femoral",
    ]
    assert frame.columns.is_unique and set(frame).isdisjoint(forbidden)
    names = frame.columns
    x = frame.to_numpy(dtype=float)
    u = x[training]
    reg = tune(u, y, names, prior, method, binary) if method != "forest" else None
    scale = Scale.fit(u, names, prior)
    est = train_model(scale.transform(u), y, method, binary, reg)
    test = scale.transform(x[held])
    p = apply(est, test, binary)
    assert np.isfinite(p).all()
    if method == "forest":
        # Fixed seed, software versions, training rows and full recipe reproduce the forest.
        return p, [
            {"feature": n, "importance": v}
            for n, v in zip(names, est.feature_importances_, strict=True)
        ]
    coef = np.ravel(est.coef_)
    intercept = float(np.ravel(est.intercept_)[0])
    linear = test @ coef + intercept
    calc = 1 / (1 + np.exp(-linear)) if binary else linear
    np.testing.assert_allclose(p, calc, atol=1e-11)
    settings = [
        {
            "penalty": reg,
            "feature": name,
            "median": scale.median[j],
            "mean": scale.center[j],
            "sd": scale.sd[j],
            "prior": scale.weight[j],
            "coefficient": coef[j],
        }
        for j, name in enumerate(names)
    ]
    settings.append({"feature": "intercept", "coefficient": intercept, "penalty": reg})
    return p, settings


def outer(d, matched=False):
    take = (
        d.PERIOD.between(12, 24).to_numpy() if matched else np.ones(len(d), dtype=bool)
    )
    for country in SOURCE:
        a = np.flatnonzero((d.NATION != country).to_numpy() & take)
        b = np.flatnonzero((d.NATION == country).to_numpy() & take)
        yield ("12_24" if matched else "external"), country, 0, a, b
    if matched:
        return
    labels = d.NATION + "_" + d.GROUP.astype(str)
    for i, (a, b) in enumerate(
        StratifiedKFold(5, shuffle=True, random_state=SEED).split(d, labels)
    ):
        yield "mixed", "both", i, a, b


def fit_all(d):
    assert d.index.equals(pd.RangeIndex(len(d)))
    w = priors()
    results, coefficients = [], []
    for design, dest, fold, a, b in [*outer(d), *outer(d, True)]:
        print(design, dest, fold, len(a), len(b), flush=True)
        for target in [GROUP, *CONTINUOUS]:
            if design == "mixed" and target != GROUP:
                continue
            binary = target == GROUP
            methods = CLASS_MODELS if binary else MEASURED
            if design == "12_24":
                methods = BASELINES if binary else MEASURED[:3]
            eligible = d["femoral" if target == "BMDF2" else target].notna().to_numpy()
            train = a[eligible[a]]
            test = b[eligible[b]]
            assert len(train) > 10 and len(test) > 10
            for method in methods:
                p, beta = estimate(d, target, method, train, test, w)
                key = {
                    "design": design,
                    "destination": dest,
                    "fold": fold,
                    "target": target,
                    "method": method,
                    "train_n": len(train),
                }
                for j, pred in zip(test, p, strict=True):
                    results.append(
                        {**key, "row": j, "truth": d.at[j, target], "prediction": pred}
                    )
                coefficients.extend({**key, **r} for r in beta)
    out = pd.DataFrame(results)
    assert not out.duplicated(["design", "target", "method", "row"]).any()
    return out, pd.DataFrame(coefficients)


def subsamples(d, train):
    y = d.GROUP.to_numpy()
    for repeat in range(10):
        rng = np.random.default_rng(SEED + repeat)
        arms = [rng.permutation(train[y[train] == k]) for k in (0, 1)]
        for fraction in [0.5, 0.75]:
            yield (
                repeat,
                fraction,
                np.sort(np.concatenate([a[: round(len(a) * fraction)] for a in arms])),
            )
