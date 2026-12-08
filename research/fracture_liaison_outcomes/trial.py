"""Analyze published Barcelona figure labels, randomized flow, and rounded arm margins."""

import argparse
import json
import re
from itertools import product
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd
from bs4 import BeautifulSoup
from scipy.optimize import linprog
from scipy.stats import fisher_exact
from statsmodels.stats.proportion import confint_proportions_2indep

from cohort import HERE, source, table

# Rows follow Figure 4 and columns follow the paired control/service labels at each visit.
VISITS = ["admission", "discharge", "6_weeks", "3_months", "6_months", "12_months"]
DRUGS = {
    "bisphosphonates": [3, 0, 32, 48, 27, 33, 20, 18, 14, 23, 6, 28],
    "calcium": [3, 2, 92, 98, 88, 8, 59, 15, 45, 18, 33, 18],
    "denosumab": [0, 2, 58, 47, 57, 0, 31, 0, 29, 5, 22, 23],
    "teriparatide": [0, 0, 2, 0, 0, 0, 0, 0, 2, 0, 0, 0],
    "vitamin_d": [15, 3, 98, 97, 88, 13, 57, 33, 47, 26, 35, 46],
    "zoledronic_acid": [2, 0, 100, 100, 2, 0, 2, 0, 4, 0, 4, 0],
}
# Figure 3 and Table 1. The CONSORT counts of 39 and 49 refer specifically to prescription.
ARMS = ["control", "service"]
N = np.array([59, 60])
DEAD = np.array([0, 8])
RX = np.array([49, 39])
ADMISSION = np.array([75.8, 85.8])
SD = np.array([19.3, 16.1])
BARTHEL = np.array(
    [[75.8, 85.8], [38.7, 45.8], [58.6, 73.6], [59.6, 74.4], [61.2, 80.1]]
)
GRID = np.arange(0, 101, 5)


def compatible_count(percent, n):
    hits = [k for k in range(n + 1) if abs(100 * k / n - percent) <= 0.5000001]
    if len(hits) != 1:
        raise ValueError((percent, n, hits))
    return hits[0]


def medication():
    matrix = np.array(list(DRUGS.values()))
    plotted = np.array([[64, 65], [44, 9], [28, 11], [24, 12], [17, 19]])
    means = matrix.mean(axis=0).reshape(-1, 2)[1:]
    # The ten plotted labels round half upward to whole percentage points.
    np.testing.assert_array_equal(np.floor(means + 0.5), plotted)
    rows = []
    bounds = []
    for i, arm in enumerate(ARMS):
        counts = []
        for drug, vals in DRUGS.items():
            for j, visit in enumerate(VISITS):
                pct = vals[2 * j + i]
                count = compatible_count(pct, int(RX[i])) if j == 5 else np.nan
                rows.append((arm, visit, drug, pct, count))
                if j == 5 and drug not in ["calcium", "vitamin_d"]:
                    counts.append(count)
        bounds.append((max(counts), min(RX[i], sum(counts))))
    averages = pd.DataFrame(
        [
            (visit, arm, means[j, i], plotted[j, i])
            for j, visit in enumerate(VISITS[1:])
            for i, arm in enumerate(ARMS)
        ],
        columns=["visit", "arm", "mean_of_six_percentages", "figure5a_percent"],
    )
    intervals = []
    for population, n, missing in [
        ("respondents", RX, np.zeros(2, int)),
        ("randomized_alive_with_prescription", N, N - DEAD - RX),
    ]:
        ends = np.array(bounds, dtype=float)
        ends[:, 1] += missing
        low, hi = (ends / n[:, None]).T
        intervals.append((population, *np.ravel(ends), low[1] - hi[0], hi[1] - low[0]))
    return (
        pd.DataFrame(
            rows,
            columns=[
                "arm",
                "visit",
                "drug",
                "percent",
                "compatible_respondents_at_year",
            ],
        ),
        averages,
        pd.DataFrame(
            intervals,
            columns=[
                "population",
                "control_min",
                "control_max",
                "service_min",
                "service_max",
                "difference_low",
                "difference_high",
            ],
        ),
    )


def moment_bounds(f, n, mu, sd, keep):
    """Bound mean prediction in an unknown retained subset under full-arm rounded moments.

    Enumerate the feasible integer sums of baseline scores. Relax histogram counts to
    nonnegative reals to obtain conservative outer bounds for the actual people.
    """
    ans = []
    for total in range(0, 100 * n + 1, 5):
        if abs(total / n - mu) > 0.05 + 1e-9:
            continue
        ss0 = total**2 / n
        sslo = ss0 + (n - 1) * (sd - 0.05) ** 2
        sshi = ss0 + (n - 1) * (sd + 0.05) ** 2
        # Scores are multiples of five, and their squared sum is a multiple of 25.
        lo = 25 * np.ceil((sslo - 1e-9) / 25)
        hi = 25 * np.floor((sshi + 1e-9) / 25)
        if lo > hi:
            continue
        both = np.tile(GRID, 2)
        aeq = [np.ones(len(both)), both, np.repeat([1, 0], len(GRID))]
        aub = [both**2, -(both**2)]
        target = np.r_[f, np.zeros(len(f))] / keep
        limits = []
        for direction in (1, -1):
            r = linprog(
                direction * target,
                A_eq=aeq,
                b_eq=[n, total, keep],
                A_ub=aub,
                b_ub=[hi, -lo],
                bounds=(0, None),
                method="highs",
            )
            if not r.success:
                break
            limits.append(direction * r.fun)
        if len(limits) == 2:
            ans.append(limits)
    if not ans:
        raise ValueError((n, mu, sd, keep))
    return np.min(ans, axis=0)[0], np.max(ans, axis=0)[1]


def baselines():
    f = pd.read_csv(HERE / "forecasts.csv")
    rows = []
    for e in ("month6", "year1", "year1_with_death"):
        d = f[f.endpoint == e].set_index("baseline_score").loc[GRID]
        for method in d.columns.drop("endpoint"):
            for scenario, keep in [
                ("all_assigned", N),
                ("year_survivors_if_complete", N - DEAD),
                ("prescription_n_sensitivity", RX),
            ]:
                if e == "month6" and scenario != "all_assigned":
                    continue
                b = [
                    moment_bounds(d[method].to_numpy(), int(n), mu, sd, int(k))
                    for n, mu, sd, k in zip(N, ADMISSION, SD, keep, strict=True)
                ]
                rows.append(
                    (
                        e,
                        method,
                        scenario,
                        *b[0],
                        *b[1],
                        b[1][0] - b[0][1],
                        b[1][1] - b[0][0],
                    )
                )
    return pd.DataFrame(
        rows,
        columns=[
            "endpoint",
            "method",
            "population",
            "control_low",
            "control_high",
            "service_low",
            "service_high",
            "difference_low",
            "difference_high",
        ],
    )


def sensitivity():
    means = BARTHEL[-1]
    delta = (means * (N - DEAD) / N)[1] - (means * (N - DEAD) / N)[0]
    rows = []
    for missed_c, missed_s in product(range(int(N[0])), range(int(N[1] - DEAD[1]))):
        missing = np.array([missed_c, missed_s])
        assessed = N - DEAD - missing
        base = assessed * means / N
        low = base[1] - (base[0] + 100 * missing[0] / N[0])
        high = base[1] + 100 * missing[1] / N[1] - base[0]
        rows.append((missed_c, missed_s, *assessed, low, high))
    out = pd.DataFrame(
        rows,
        columns=[
            "missing_control_survivors",
            "missing_service_survivors",
            "assessed_control",
            "assessed_service",
            "gap_min",
            "gap_max",
        ],
    )
    assert np.isclose(out.iloc[0].gap_min, delta)
    return out


def published_baseline(cache):
    cached = cache / "spain-table1.html"
    if cached.exists():
        data = cached.read_bytes()
    else:
        url = "https://link.springer.com/article/10.1007/s00198-026-08219-8/tables/1"
        with urlopen(url, timeout=45) as response:
            data = response.read()
    html = BeautifulSoup(data, "html.parser")
    rows = {
        row[0]: row
        for r in html.select("tr")
        if (row := [" ".join(c.stripped_strings) for c in r.select("th,td")])
    }
    for name, means, sds in [
        ("admission", ADMISSION, SD),
        ("discharge", BARTHEL[1], [12.2, 11.8]),
    ]:
        row = rows[f"Barthel at {name}"]
        values = [list(map(float, re.findall(r"\d+\.\d+", cell))) for cell in row[1:3]]
        np.testing.assert_array_equal(values, np.column_stack((means, sds)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for i in range(2, 6):
        source(a.cache, f"spain-fig{i}.png")
    published_baseline(a.cache)
    med, avg, intervals = medication()
    trajectory = pd.DataFrame(BARTHEL, columns=ARMS).assign(
        visit=["admission", "discharge", "3_months", "6_months", "12_months"]
    )
    trajectory["service_minus_control"] = trajectory.service - trajectory.control
    registry = (
        json.loads((a.cache / "spain-registry.json").read_text())
        if (a.cache / "spain-registry.json").exists()
        else None
    )
    if registry is None:
        with urlopen(
            "https://clinicaltrials.gov/api/v2/studies/NCT05266755", timeout=30
        ) as r:
            registry = json.load(r)
    outcomes = registry["protocolSection"]["outcomesModule"]
    assert [r["measure"] for r in outcomes["primaryOutcomes"]] == [
        "Number of Deaths",
        "Number of Falls",
        "Percentage of patients with adequated Osteoporotic treatment",
    ]
    assert registry["protocolSection"]["identificationModule"]["nctId"] == "NCT05266755"
    assert (
        outcomes["secondaryOutcomes"][0]["measure"] == "Barthel at the end of follow up"
    )
    assert not registry["hasResults"]
    lo, hi = confint_proportions_2indep(8, 60, 0, 59, method="newcomb", compare="diff")
    mortality = pd.DataFrame(
        [
            {
                "service_deaths": 8,
                "control_deaths": 0,
                "difference": 8 / 60,
                "lower": lo,
                "upper": hi,
                "fisher_p": fisher_exact([[8, 52], [0, 59]]).pvalue,
            }
        ]
    )
    for df, name in [
        (med, "prescriptions.csv"),
        (avg, "mean_prescriptions.csv"),
        (intervals, "coverage_bounds.csv"),
        (trajectory, "trial_function.csv"),
        (baselines(), "case_mix.csv"),
        (sensitivity(), "missingness.csv"),
        (mortality, "mortality.csv"),
    ]:
        table(df, name, a.write)


if __name__ == "__main__":
    main()
