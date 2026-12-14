"""Survey-linearized associations and whole-wave prediction of two different outcomes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t
from sklearn.ensemble import ExtraTreesRegressor

from cohort import load, publish

MAIN = {"bone": "neck", "lung": "fev"}
EXTRA = {"bone": "total", "lung": "ratio"}
SEED = 12612


def frame(d, project, cycle=False):
    """Unfitted design. Fixed categories across waves, imputed within training rows only."""
    a = d.RIDAGEYR / 10 - 6
    out = pd.DataFrame(
        {
            "age10": a,
            "age2": a * a,
            "height": d.BMXHT,
            "bmi": d.BMXBMI,
            "income": d.INDFMPIR,
            "education": d.education,
            "diabetes": d.diabetes,
            "serum_cr": d.LBXSCR,
            "current": d.smoke.eq("current"),
        },
        index=d.index,
    )
    if project == "bone":
        out = out.assign(
            never=d.smoke.eq("never"),
            unknown_smoke=d.smoke.eq("missing"),
            hormone=d.hormone,
            bone_rx=d.bone_rx,
        )
    else:
        out["male"] = d.RIAGENDR.eq(1)
    for i in (1, 2, 4, 5):
        out[f"race_{i}"] = d.RIDRETH1.eq(i)
    if cycle:
        for k in ("D", "E"):
            out["wave_" + k] = d.wave.eq(k)
    return out.astype(float)


def design(data, n):
    """Fit the median, flags and column removal on the first n rows."""
    x = data.to_numpy(dtype=float)
    any_train = np.isfinite(x[:n]).any(axis=0)
    x = x[:, any_train]
    names = list(data.columns[any_train])
    missing = ~np.isfinite(x)
    med = np.nanmedian(x[:n], axis=0)
    a = np.where(missing, med, x)
    use = missing[:n].any(axis=0)
    a = np.column_stack([a, missing[:, use]])
    names.extend([f"missing_{k}" for k in data.columns[any_train][use]])
    keep = np.ptp(a[:n], axis=0) > 1e-10
    return np.column_stack([np.ones(len(a)), a[:, keep]]), [
        "intercept",
        *np.array(names)[keep],
    ]


def measurements(d, project, covariates, cycle=False):
    x = frame(d, project, cycle)
    if covariates == "ratios":
        x["daidzein"] = d.daidzein - d.urine
        x["genistein"] = d.genistein - d.urine
    else:
        x["urine"] = d.urine
        if covariates in ("baseline", "both"):
            x["daidzein"] = d.daidzein
        if covariates in ("genistein", "both"):
            x["genistein"] = d.genistein
    return x


def fit_linear(x, y, w):
    root = np.sqrt(w / w.mean())
    a = x * root[:, None]
    b = y * root if y.ndim == 1 else y * root[:, None]
    return np.linalg.lstsq(a, b, rcond=1e-11)[0]


def linearization(d, basis, influence):
    """Ultimate cluster variance, centering influence totals within each design stratum."""
    pc = basis[basis.wave.isin(d.wave.unique())].copy()
    s = pd.Series(influence, index=d.index).groupby(d.psu).sum()
    assert set(s.index) <= set(pc.psu)
    pc["u"] = pc.psu.map(s).fillna(0.0)
    g = pc.groupby("stratum").u
    n = g.transform("size")
    assert n.min() >= 2
    v = np.sum((pc.u - g.transform("mean")) ** 2 * n / (n - 1))
    return np.sqrt(v), len(pc) - g.ngroups


def estimate(d, project, endpoint, basis, spec):
    x, names = design(measurements(d, project, spec, True), len(d))
    y = d[endpoint].values
    w = d.w.values / d.w.mean()
    j = names.index("genistein")
    z = x[:, j]
    nuisance = np.delete(x, j, axis=1)
    # Frisch-Waugh-Lovell residuals avoid inverting any aliased nuisance columns.
    z0 = z - nuisance @ fit_linear(nuisance, z, w)
    beta = fit_linear(x, y, w)
    resid = y - x @ beta
    norm = w @ np.square(z0)
    assert norm > 1.0e-8
    np.testing.assert_allclose(beta[j], (w * z0) @ y / norm, rtol=1e-7, atol=1e-7)
    se, df = linearization(d, basis, w * z0 * resid / norm)
    margin = t.ppf(0.975, df) * se
    return {
        "spec": spec,
        "n": len(y),
        "design_df": df,
        "coefficient": beta[j],
        "se": se,
        "lo": beta[j] - margin,
        "hi": beta[j] + margin,
        "p": 2 * t.sf(abs(beta[j]) / se, df),
        "daidzein_coef": beta[names.index("daidzein")]
        if "daidzein" in names
        else np.nan,
        "log_correlation": d.genistein.corr(d.daidzein),
    }


def associations(samples, basis):
    rows = []
    for project, d in samples.items():
        groups = {"pooled": d, **dict(list(d.groupby("wave")))}
        if project == "bone":
            groups["no_hormone_or_bone_rx"] = d[d.hormone.eq(0) & d.bone_rx.eq(0)]
        else:
            groups.update({"ratio_below_70": d[d.ratio < 70]})
        for status in ["current", "former"]:
            groups[status] = d.loc[d.smoke.eq(status)]
        for tag, z in groups.items():
            for outcome in (MAIN[project], EXTRA[project]):
                for spec in (
                    ["both", "genistein", "ratios"] if tag == "pooled" else ["both"]
                ):
                    rows.append(
                        {
                            "project": project,
                            "outcome": outcome,
                            "sample": tag,
                            **estimate(z, project, outcome, basis, spec),
                        }
                    )
    return pd.DataFrame(rows)


def predict(train, test, project):
    n = len(train)
    s = pd.concat([train, test], verify_integrity=True)
    y = train[[MAIN[project], EXTRA[project]]].to_numpy()
    w = train.w.to_numpy()
    mean = np.average(y, axis=0, weights=w)
    out = {("mean", "constant"): np.tile(mean, (len(test), 1))}
    for key in ["baseline", "both", "genistein"]:
        x, _ = design(measurements(s, project, key), n)
        x0, x1 = x[:n], x[n:]
        out[("linear", key)] = x1 @ fit_linear(x0, y, w)
        for j in range(y.shape[1]):
            m = ExtraTreesRegressor(
                n_estimators=300,
                min_samples_leaf=10,
                max_features=0.75,
                random_state=SEED,
                n_jobs=1,
            )
            m.fit(x0[:, 1:], y[:, j], sample_weight=w)
            out.setdefault(("trees", key), np.zeros((len(test), y.shape[1])))[:, j] = (
                m.predict(x1[:, 1:])
            )
    return out


def prediction(samples):
    rows = []
    for project, d in samples.items():
        for cycle, te in d.groupby("wave"):
            tr = d.loc[d.wave.ne(cycle)]
            assert len(set(tr.psu) & set(te.psu)) == 0
            rng = np.random.default_rng(SEED)
            shuffle = rng.permutation(len(tr))
            for fraction in (0.5, 0.75, 1.0):
                fitting = tr.iloc[shuffle[: round(len(tr) * fraction)]]
                pred = predict(fitting, te, project)
                for j, endpoint in enumerate([MAIN[project], EXTRA[project]]):
                    y = te[endpoint].values
                    w = te.w.values
                    for (name, spec), v in pred.items():
                        e = v[:, j] - y
                        rows.append(
                            {
                                "project": project,
                                "outcome": endpoint,
                                "wave": cycle,
                                "fraction": fraction,
                                "training_n": len(fitting),
                                "test_n": len(te),
                                "model": name,
                                "spec": spec,
                                "survey_weight": w.sum(),
                                "squared": w @ (e**2),
                                "absolute": w @ np.abs(e),
                            }
                        )
            print(project, cycle, "complete", flush=True)
    by = pd.DataFrame(rows)
    group = ["project", "outcome", "fraction", "model", "spec"]
    pool = by.groupby(group, as_index=False)[
        ["test_n", "survey_weight", "squared", "absolute"]
    ].sum()
    perf = pd.concat([by, pool.assign(wave="pooled")], ignore_index=True)
    perf["mse"] = perf.squared / perf.survey_weight
    perf["rmse"] = np.sqrt(perf.mse)
    perf["mae"] = perf.absolute / perf.survey_weight
    keys = [k for k in group if k != "spec"] + ["wave"]
    ref = perf.loc[perf.spec.eq("baseline"), keys + ["mse"]].rename(
        columns={"mse": "reference"}
    )
    perf = perf.merge(ref, how="left", on=keys, validate="many_to_one")
    perf["gain_pct"] = 100 * (1 - perf.mse / perf.reference)
    return perf.drop(columns=["survey_weight", "squared", "absolute", "reference"])


def decide(signs, errors):
    rows = []
    for project, endpoint in MAIN.items():
        z = signs[signs.outcome == endpoint]
        main = z[z.spec == "both"].set_index("sample")
        pooled = main.loc["pooled"]
        cycles = main[main.index.isin(["D", "E", "F"])]
        ratio = z.loc[z.spec == "ratios", "coefficient"].item()
        a = errors[
            (errors.outcome == endpoint)
            & (errors.spec == "both")
            & (errors.fraction == 1.0)
        ]
        held = a.loc[a.wave != "pooled"]
        both = a.loc[a.wave == "pooled"]
        assert len(held) == len(cycles) * 2 and len(both) == 2
        checks = {
            "positive_by_wave": cycles.coefficient.min() > 0,
            "pooled_p": pooled.p < 0.025 and pooled.coefficient > 0,
            "ratio_positive": ratio > 0,
            "pooled_prediction": both.gain_pct.min() >= 1,
            "all_held_predictions": held.gain_pct.min() > 0,
        }
        rows.append(
            {
                "project": project,
                "outcome": endpoint,
                **checks,
                "qualifies": all(checks.values()),
            }
        )
    return pd.DataFrame(rows)


def run(folder, write):
    pop, design_table, meta = load(folder)
    publish(meta, False)
    assoc = associations(pop, design_table)
    print(
        assoc.query("spec=='both' and sample=='pooled'")
        .round(6)
        .to_string(index=False),
        flush=True,
    )
    perf = prediction(pop)
    choice = decide(assoc, perf)
    print(choice.to_string(index=False))
    print(
        perf.query("spec=='both' and wave=='pooled' and fraction==1")
        .round(6)
        .to_string(index=False)
    )
    publish({"associations": assoc, "prediction": perf, "decision": choice}, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.folder, args.write)
