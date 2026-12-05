"""Score held-out three-year fracture risks and fixed-capacity assessment referrals."""

import argparse

import numpy as np
from sklearn.linear_model import LogisticRegression

from cohort import EXTRA, FEATURES, HORIZON, risk_sets
from data import participants
from model import standardize
from performance import METHODS, comparisons, forecasts, write_results


def ipcw(train, test):
    t = train.time.to_numpy()
    censor = train.fracture.eq(0).to_numpy()
    stop, d, at_risk = risk_sets(t, censor, HORIZON)
    g = np.r_[1.0, np.cumprod(1 - d / at_risk.sum(axis=0))]
    before_horizon = test.time <= HORIZON
    event = (test.fracture.eq(1) & before_horizon).to_numpy()
    known = event | (~before_horizon).to_numpy()
    # Censoring survival just before a fracture, or through the horizon for an observed non-event.
    ix = np.searchsorted(stop, np.minimum(test.time.to_numpy(), HORIZON), side="left")
    ix[~before_horizon.to_numpy()] = np.searchsorted(stop, HORIZON, side="right")
    if (g[ix[known]] <= 0).any():
        raise ValueError("three-year risk lacks positivity for censoring")
    weights = np.zeros(len(test))
    weights[known] = 1 / g[ix[known]]
    return event, weights


def multivariable(train, test):
    cols = FEATURES + EXTRA
    x, xt = standardize(train[cols].to_numpy(), test[cols].to_numpy())
    events, w = ipcw(train, train)
    known = w > 0
    fit = LogisticRegression(C=1.0, max_iter=2000).fit(
        x[known], events[known], sample_weight=w[known]
    )
    test["logistic"] = fit.predict_proba(xt)[:, 1]
    test["event"], test["weight"] = ipcw(train, test)


def km(group):
    t = group.time.to_numpy()
    stop, d, exposed = risk_sets(t, group.fracture.to_numpy(dtype=bool), HORIZON)
    n = exposed.sum(axis=0)
    surv = np.prod(1 - d / n)
    risk = 1 - surv
    if not 0 < surv < 1 or (n == d).any():
        raise ValueError("non-interior KM estimate")
    # Greenwood confidence limits on the log cumulative hazard scale.
    se = (np.sum(d / (n * (n - d))) ** 0.5) / abs(np.log(surv))
    ci = 1 - np.exp(-np.exp(np.log(-np.log(surv)) + np.array([-1, 1]) * 1.96 * se))
    return dict(
        participants=len(group),
        observed_fractures=int(d.sum()),
        censored_before_3y=int(((group.fracture == 0) & (group.time <= HORIZON)).sum()),
        risk=risk,
        approx95=ci.tolist(),
    )


def selection(rows, method):
    selected = []
    for _, held in rows.groupby("fold"):
        ranked = held.sort_values([method, "key"], ascending=[False, True])
        selected.append(ranked.head(int(np.ceil(0.20 * len(held)))).index.to_numpy())
    return np.concatenate(selected)


def referral(rows, method):
    selected = selection(rows, method)
    chosen = rows.loc[selected]
    weighted = rows.weight * rows.event
    return dict(
        assessed=len(chosen),
        observed_fractures=int(chosen.event.sum()),
        weighted_case_capture=float(weighted.loc[selected].sum() / weighted.sum()),
        observed_fractures_per_100_assessed=float(100 * chosen.event.mean()),
    )


def paired_capture(rows):
    """Bootstrap fixed held-out referral lists over observed weighted fracture cases."""
    cases = rows[rows.event]
    model = cases.index.isin(selection(rows, "primary")).astype(float)
    age = cases.index.isin(selection(rows, "Age")).astype(float)
    w = cases.weight.to_numpy()
    rng = np.random.default_rng(20261205)
    indices = rng.integers(len(cases), size=(5000, len(cases)))
    delta = model - age
    estimates = (w[indices] * delta[indices]).sum(axis=1) / w[indices].sum(axis=1)
    return dict(
        difference=float(np.average(delta, weights=w)),
        bootstrap95=np.quantile(estimates, [0.025, 0.975]).tolist(),
    )


def study(refit=False):
    rows = forecasts(participants(), multivariable, refit)
    methods = METHODS + ["logistic"]
    rows[methods] = rows[methods].clip(0, 1)
    losses = (
        rows.weight.to_numpy()[:, None]
        * (rows[methods].to_numpy() - rows.event.to_numpy()[:, None]) ** 2
    )
    result = comparisons(losses, methods, rmse=False)
    result["overall"] = km(rows)
    result["by_observed_therapy"] = {
        int(v): km(group) for v, group in rows.groupby("arm")
    }
    result["mean_prediction"] = {m: rows[m].mean() for m in methods}
    result["referral"] = {m: referral(rows, m) for m in methods + ["Age"]}
    result["exploratory_case_capture_difference_vs_age"] = paired_capture(rows)
    result["max_censoring_weight"] = float(rows.weight.max())
    write_results(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refit", action="store_true")
    study(parser.parse_args().refit)
