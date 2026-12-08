"""Score the external forecasts and reconstruct the Taiwanese before–after comparison."""

import argparse
import hashlib
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd
from data import HERE, OUTCOMES, TW, passages, save
from scipy.stats import norm

TABLE_HASH = {
    "001": "f55a50d87fd86ec7b5a1c1e636e416c9958267685eeed9cb115c5b923e0a5d02",
    "003": "d7361c55d040d1cc2a55cff57d132db691863301bc93891fe222737b9e721ed2",
}
GROUPS = ["eGFR >=30", "G4-5", "Dialysis"]
Z = norm.ppf(0.975)


def source_table(article, key):
    (s,) = [
        x
        for x in article
        if x["infons"].get("type") == "table" and x["infons"]["id"].endswith("t" + key)
    ]
    assert hashlib.sha256(s["text"].encode()).hexdigest() == TABLE_HASH[key]
    rows = [
        [" ".join("".join(c.itertext()).split()) for c in row]
        for row in ET.fromstring(s["infons"]["xml"]).findall(".//tr")
    ]
    header = " ".join(rows[0])
    ns = [int(v) for v in re.findall(r"n\s*=\s*([0-9]+)", header)]
    return {r[0].rstrip(" ‡§†"): r[1:] for r in rows}, ns


def rounded(k, n, tenths):
    # A published percentage in tenths of 1%, with half-up rounding.
    return (2 * tenths - 1) * n <= 2000 * k < (2 * tenths + 1) * n


def unique_count(n, tenths):
    (k,) = [k for k in range(n + 1) if rounded(k, n, tenths)]
    return k


def observations(cache):
    article = passages(cache, TW)
    all_rows, ns = source_table(article, "001")
    period_rows, ns_high = source_table(article, "003")
    assert ns == [2957, 150, 101] and ns_high == [132, 119]
    all_frame = pd.DataFrame({"stage": GROUPS, "n": ns})
    high = pd.DataFrame({"period": ["before", "after"], "n": ns_high})
    for outcome, item in [("any", "Hypocalcemia"), ("severe", "Severe hypocalcemia")]:
        all_frame[outcome] = [int(all_rows[item][i * 2]) for i in range(3)]
        high[outcome] = [int(period_rows[item][i * 2]) for i in range(2)]
    dialysis = high[["period"]].copy()
    dialysis["n"] = [int(period_rows["Dialysis"][i * 2]) for i in range(2)]
    # First and last pairs of bars in the authors' Figure 3 (one decimal place).
    for outcome, pct in [("any", [245, 115]), ("severe", [122, 19])]:
        dialysis[outcome] = [
            unique_count(n, p) for n, p in zip(dialysis.n, pct, strict=True)
        ]
    cols = ["n", "any", "severe"]
    remainder = high.copy()
    remainder[cols] = high[cols] - dialysis[cols]
    phases = pd.concat(
        [
            remainder.assign(stage="G4-5"),
            dialysis.assign(stage="Dialysis"),
            high.assign(stage="advanced combined"),
        ],
        ignore_index=True,
    )
    check = phases.groupby("stage")[cols].sum()
    for stage in GROUPS[1:]:
        np.testing.assert_array_equal(
            check.loc[stage], all_frame.set_index("stage").loc[stage, cols]
        )
    return all_frame, phases


def interval(k, n):
    p = k / n
    scale = 1 + Z**2 / n
    center = (p + Z**2 / (2 * n)) / scale
    width = Z * np.sqrt(p * (1 - p) / n + Z**2 / (4 * n * n)) / scale
    return max(0, center - width), min(1, center + width)


def rd(k0, n0, k1, n1):
    before, after = k0 / n0, k1 / n1
    l0, h0 = interval(k0, n0)
    l1, h1 = interval(k1, n1)
    d = after - before
    return (
        d,
        d - np.hypot(after - l1, h0 - before),
        d + np.hypot(h1 - after, before - l0),
    )


def secular(all_frame):
    # Figure 2a gives rates but omits the lower-risk pre/post denominators.
    r = all_frame.iloc[0]
    admissible = []
    for n0 in range(1, r.n):
        n1 = r.n - n0
        for severe0 in range(r.severe + 1):
            if not rounded(severe0, n0, 1) or not rounded(r.severe - severe0, n1, 1):
                continue
            for any0 in range(severe0, r["any"] + 1):
                any1 = r["any"] - any0
                severe1 = r.severe - severe0
                if (
                    rounded(any0, n0, 21)
                    and rounded(any1, n1, 29)
                    and rounded(any0 - severe0, n0, 20)
                    and rounded(any1 - severe1, n1, 28)
                ):
                    admissible.append(
                        (
                            n0,
                            n1,
                            any0,
                            any1,
                            severe0,
                            severe1,
                            any1 / n1 - any0 / n0,
                            severe1 / n1 - severe0 / n0,
                        )
                    )
    scenarios = pd.DataFrame(
        admissible,
        columns=[
            "n_before",
            "n_after",
            "any_before",
            "any_after",
            "severe_before",
            "severe_after",
            "any_difference",
            "severe_difference",
        ],
    )
    assert len(scenarios) > 0
    return pd.DataFrame(
        {
            "field": scenarios.columns,
            "minimum": scenarios.min().to_numpy(),
            "maximum": scenarios.max().to_numpy(),
            "admissible_tables": len(scenarios),
        }
    )


def evaluate(cache, write):
    all_frame, phases = observations(cache)
    ref = all_frame.melt(
        id_vars=["stage", "n"],
        value_vars=list(OUTCOMES),
        var_name="outcome",
        value_name="cases",
    )
    fp = pd.read_csv(HERE / "forecasts.csv")
    scored = ref.merge(fp, on=["stage", "outcome"], validate="one_to_many")
    scored["observed"] = scored.cases / scored.n
    scored["expected"] = scored.risk * scored.n
    scored["abs_error"] = abs(scored.risk - scored.observed)
    scored["squared_error_sum"] = (
        scored.cases * (1 - scored.risk) ** 2
        + (scored.n - scored.cases) * scored.risk**2
    )
    scores = []
    for (method, outcome), g in scored.groupby(["method", "outcome"]):
        adv = g[g.stage != "eGFR >=30"]
        scores.append(
            (
                method,
                outcome,
                adv.abs_error.mean(),
                g.squared_error_sum.sum() / g.n.sum(),
                adv.expected.sum(),
                adv.cases.sum(),
            )
        )
    phasescores = (
        phases[phases.stage.isin(GROUPS)]
        .melt(
            id_vars=["stage", "period", "n"],
            value_vars=list(OUTCOMES),
            var_name="outcome",
            value_name="cases",
        )
        .merge(fp, on=["stage", "outcome"])
    )
    phasescores["expected"] = phasescores.n * phasescores.risk
    contrasts = []
    for stage, g in phases.groupby("stage"):
        g = g.set_index("period")
        for outcome in OUTCOMES:
            k0, k1 = g.at["before", outcome], g.at["after", outcome]
            n0, n1 = g.at["before", "n"], g.at["after", "n"]
            contrasts.append((stage, outcome, k0, n0, k1, n1, *rd(k0, n0, k1, n1)))
    contrast = pd.DataFrame(
        contrasts,
        columns=[
            "stage",
            "outcome",
            "before_cases",
            "before_n",
            "after_cases",
            "after_n",
            "difference",
            "low95",
            "high95",
        ],
    )
    std = []
    for outcome in OUTCOMES:
        g = contrast[contrast.stage.isin(GROUPS) & contrast.outcome.eq(outcome)]
        w = (g.before_n + g.after_n) / sum(g.before_n + g.after_n)
        b = sum(w * g.before_cases / g.before_n)
        a = sum(w * g.after_cases / g.after_n)
        std.append((outcome, b, a, a - b))
    for name, d in [
        ("source_counts", all_frame),
        ("program_counts", phases),
        ("held_risks", scored),
        (
            "scores",
            pd.DataFrame(
                scores,
                columns=[
                    "method",
                    "outcome",
                    "advanced_mean_abs_error",
                    "all_brier",
                    "advanced_expected",
                    "advanced_observed",
                ],
            ),
        ),
        ("period_forecasts", phasescores),
        ("program_differences", contrast),
        (
            "standardized",
            pd.DataFrame(std, columns=["outcome", "before", "after", "difference"]),
        ),
        ("secular_bounds", secular(all_frame)),
    ]:
        save(name + ".csv", d, write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    evaluate(a.cache, a.write)
