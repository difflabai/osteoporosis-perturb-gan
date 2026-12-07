"""Audit the frozen scores, exploratory duration fits and chart-review arithmetic independently."""

import json
from math import comb

import numpy as np
from scipy.optimize import minimize
from scipy.stats import poisson
from score import PER, ROOT


def loss(beta, counts, time, duration):
    mean = time / PER * np.exp(beta[0] + beta[1] * duration)
    return sum(mean - counts * np.log(mean))


def verify():
    r = json.loads((ROOT / "results.json").read_text())
    o = json.loads((ROOT / "observations.json").read_text())
    s = json.loads((ROOT / "sensitivity.json").read_text())
    d = json.loads((ROOT / "development.json").read_text())
    k = np.array(o["north"]["compatible_event_counts"][0])
    t = np.array(o["north"]["person_years"])
    assert (
        sum(k) == 107
        and sum(d["cases"]) == 128
        and len(list((ROOT / "weights").glob("*.npz"))) == 8
    )
    np.testing.assert_array_equal(k, [8, 14, 20, 25, 27, 13])
    for key, rows in r["forecasts"].items():
        for forecast, domain, select in (
            ("unadjusted", "external", slice(None)),
            ("early_calibrated", "early_calibrated", slice(2, None)),
        ):
            q = np.array(rows[forecast])
            m = q[select] * t[select] / PER
            expected = (
                2
                * (
                    poisson.logpmf(k[select], k[select]) - poisson.logpmf(k[select], m)
                ).sum()
            )
            np.testing.assert_allclose(expected, r[domain][key]["deviance"])
            if domain == "early_calibrated":
                np.testing.assert_allclose((q[:2] @ t[:2]) / PER, k[:2].sum())
    assert not r["advances"]
    for row in s["local_duration"]["forecasts"]:
        if row["method"] != "local_slope":
            continue
        n = row["local_years_under"] // 2
        mid = np.array([1.0, 3.0, 5.0, 7.0, 9.0, row["upper_midpoint"]])

        fit = minimize(
            loss,
            [1.0, 0.3],
            args=(k[:n], t[:n], mid[:n]),
            method="Nelder-Mead",
            options={"xatol": 1e-10, "fatol": 1e-10},
        )
        assert fit.success
        np.testing.assert_allclose(
            np.exp(fit.x[0] + fit.x[1] * mid[-2:]), row["late_cells"], rtol=2e-6
        )
    for row in s["chart_review"]:
        total = row["candidate_cases"]
        sample = row["review_n"]
        distributions = []
        for cases in range(total + 1):
            mass = [
                comb(cases, x) * comb(total - cases, sample - x)
                if x <= cases and sample - x <= total - cases
                else 0
                for x in range(sample + 1)
            ]
            assert sum(mass) == comb(total, sample)
            distributions.append(mass)
        for x, interval in enumerate(row["confirmed_total_intervals_from_0_to_20"]):
            choices = [
                i
                for i, mass in enumerate(distributions)
                if 40 * min(sum(mass[: x + 1]), sum(mass[x:])) >= comb(total, sample)
            ]
            assert [min(choices), max(choices)] == interval
        lo, hi = row["northern_adjacent_rates"]
        admissible = [
            i for i in range(total + 1) if lo <= i * PER / row["person_years"] <= hi
        ]
        assert [min(admissible), max(admissible)] == row["compatible_confirmed"]
    print(
        "Verified case allocation, Poisson likelihoods, local regressions and exact chart-review intervals"
    )


if __name__ == "__main__":
    verify()
