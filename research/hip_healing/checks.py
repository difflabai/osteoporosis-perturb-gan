"""Verify source anomalies and examine uncertainty after the primary scores are locked."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import ARMS, HERE, baseline, get_rows, source, table
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string
from scipy.stats import t
from score import read_visits, welch


def source_check(cache, data, write):
    book = load_workbook(source(cache), read_only=True, data_only=True)
    try:
        active = list(book["teriparatide group"].values)[4:]
        trailing = list(book["placebo group"].values)[29:]
    finally:
        book.close()
    assert len(trailing) == 4
    for left, right in zip(active[-4:], trailing):
        assert left[:68] == right[:68]
        assert right[column_index_from_string("DU") - 1] is None
        assert right[column_index_from_string("FM") - 1] is None
    design = baseline(get_rows(cache))
    affected = design.index[design.row >= 46]
    sensitivity = []
    for w, v in data.groupby("week"):
        a, b = [v[v.arm == arm] for arm in ARMS[::-1]]
        if w in (12, 24):
            sensitivity.append(
                {"week": w, **welch(a[~a.subject.isin(affected)].hhs, b.hhs)}
            )
        # Death flags are final disposition; all three deaths occurred after week 12.
        if w == 24:
            assert b.death.sum() == 3 and a.death.sum() == 0
            assert b.loc[b.death, ["hhs", "tug", "chair"]].isna().all().all()
    table("omit_repeated_ids.csv", sensitivity, write)
    bounds = []
    for (arm, week), g in data.query("week in [12, 24]").groupby(["arm", "week"]):
        dead = g.death if week == 24 else pd.Series(False, index=g.index)
        yes = g.ambulation.eq("community")
        unknown = g.ambulation.eq("unrecorded") & ~dead
        bounds.append(
            {
                "arm": arm,
                "week": week,
                "alive_community": yes.sum(),
                "unknown_alive": unknown.sum(),
                "known_dead": dead.sum(),
                "possible_min": yes.sum(),
                "possible_max": (yes | unknown).sum(),
            }
        )
    table("community_bounds.csv", bounds, write)


def subgroup_check(data, write):
    h = data.query("held and week==12").set_index("subject").sort_index()
    f = pd.read_csv(HERE / "forecasts.csv")
    decision = (
        f.query("method=='primary_3000'").set_index("subject").loc[h.index, "offer8"]
    )
    ridge = f.query("method=='ridge'").set_index("subject").loc[h.index]
    treated = h.arm.eq("teriparatide").to_numpy()
    y, offer = h.hhs.to_numpy(float), decision.to_numpy(bool)
    # The prespecified raw estimate has an extra treated patient among the offers.
    # Use arm-specific ridge predictions trained without the held outcomes to
    # reduce assignment noise in a secondary augmented estimate.
    v = offer * (
        (ridge.teriparatide - ridge.placebo).to_numpy()
        + 2
        * np.where(
            treated, y - ridge.teriparatide.to_numpy(), ridge.placebo.to_numpy() - y
        )
    )
    rng = np.random.default_rng(12025)
    samples = np.column_stack(
        [
            rng.choice(i, (20000, len(i)))
            for i in [np.flatnonzero(~treated), np.flatnonzero(treated)]
        ]
    )
    lo, hi = np.quantile(v[samples].mean(1), [0.025, 0.975])
    table(
        "adjusted_policy.csv", [{"gain": v.mean(), "lower95": lo, "upper95": hi}], write
    )
    out = []
    for flagged in [True, False]:
        sel = h[decision == flagged]
        a, b = [sel.loc[sel.arm.eq(arm), "hhs"] for arm in ARMS[::-1]]
        out.append({"offered": flagged, **welch(a, b)})
    table("offer_groups.csv", out, write)


def trial_adjustment(data, write):
    d = data.query("week==12").copy()
    x = np.column_stack(
        [
            np.ones(len(d)),
            d.arm.eq("teriparatide"),
            d.age - d.age.mean(),
            d.preop_hhs - d.preop_hhs.mean(),
        ]
    ).astype(float)
    y = d.hhs.to_numpy(float)
    inv = np.linalg.inv(x.T @ x)
    beta = inv @ x.T @ y
    resid = y - x @ beta
    leverage = np.sum((x @ inv) * x, axis=1)
    se = np.sqrt(
        (inv @ (x.T @ (x * (resid / (1 - leverage))[:, None] ** 2)) @ inv)[1, 1]
    )
    span = t.ppf(0.975, len(y) - x.shape[1]) * se
    table(
        "baseline_adjusted.csv",
        [
            {
                "week": 12,
                "n": len(y),
                "hhs_difference": beta[1],
                "lower95": beta[1] - span,
                "upper95": beta[1] + span,
            }
        ],
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    data = read_visits(a.cache)
    source_check(a.cache, data, a.write)
    subgroup_check(data, a.write)
    trial_adjustment(data, a.write)
