"""Bound low positioning-pain counts from the independent randomized trial's quartiles."""

import argparse
import hashlib
import itertools
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from cohort import table
from scipy.stats import t

URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10503118.1/PMC10503118.1.xml"
SHA = "637a31e78da5b22441f6aebd05f58a233fb21f4ac546427671a648d3c5d87821"
METHODS = ["linear", "weibull", "hazen", "inverted_cdf", "averaged_inverted_cdf"]
QUANTILES = np.array([0.25, 0.5, 0.75])


def article(cache):
    cache.mkdir(exist_ok=True, parents=True)
    p = cache / "koksal.xml"
    if not p.exists():
        r = requests.get(URL, timeout=30)
        r.raise_for_status()
        if hashlib.sha256(r.content).hexdigest() != SHA:
            raise ValueError("Independent trial changed")
        p.write_bytes(r.content)
    assert hashlib.sha256(p.read_bytes()).hexdigest() == SHA
    return ET.parse(p)


def rows(article, label):
    node = next(t for t in article.iter("table-wrap") if t.findtext("label") == label)
    return [
        [" ".join("".join(c.itertext()).split()) for c in tr] for tr in node.iter("tr")
    ]


def count_bounds(n, quartiles, method, tolerance):
    # For each possible responder count, construct the smallest sorted integer
    # witness compatible with all three disjoint order-statistic pairs.
    ranks = np.quantile(np.arange(n), QUANTILES, method=method)
    pairs = [(int(np.floor(r)), int(np.ceil(r)), r - np.floor(r)) for r in ranks]
    assert all(pairs[i][1] < pairs[i + 1][0] for i in range(2))
    feasible = []
    for k in range(n + 1):
        lower = np.r_[np.zeros(k, dtype=int), np.full(n - k, 4)]
        upper = np.r_[np.full(k, 3), np.full(n - k, 10)]
        witness = lower.copy()
        for (i, j, f), target in zip(pairs, quartiles, strict=True):
            a_vals = range(witness[i], upper[i] + 1)
            b_vals = range(witness[j], upper[j] + 1)
            candidates = [
                (b, a)
                for a, b in itertools.product(a_vals, b_vals)
                if a <= b
                and (i != j or a == b)
                and abs((1 - f) * a + f * b - target) <= tolerance + 1e-10
            ]
            if not candidates:
                break
            b, a = min(candidates)
            witness[i], witness[j] = a, b
            witness = np.maximum.accumulate(witness)
        else:
            assert (witness <= 3).sum() == k and np.all(witness <= upper)
            assert np.all(
                abs(np.quantile(witness, QUANTILES, method=method) - quartiles)
                <= tolerance + 1e-10
            )
            feasible.append(k)
    if not feasible:
        raise ValueError((n, quartiles, method))
    return min(feasible), max(feasible)


def extract(cache, write):
    doc = article(cache)
    a, b, c = [rows(doc, f"Table {i}") for i in [1, 2, 3]]
    assert a[0][1:3] == ["PENG Group (n:40)", "Control Group (n:41)"]
    pain = next(row for row in b if row[0] == "Positioning NRS")
    result = []
    for n, cell in zip([40, 41], pain[1:3], strict=True):
        median, q1, q3 = map(float, re.findall(r"\d+(?:\.\d+)?", cell))
        result.append((n, np.array([q1, median, q3])))
    limits = []
    for method, tol in itertools.product(METHODS, [0, 0.5]):
        (p_lo, p_hi), (c_lo, c_hi) = [
            count_bounds(n, q, method, tol) for n, q in result
        ]
        limits.append(
            (
                method,
                tol,
                p_lo,
                p_hi,
                c_lo,
                c_hi,
                p_lo / 40 - c_hi / 41,
                p_hi / 40 - c_lo / 41,
                (p_lo - c_hi - 1) / 42,
                (p_hi + 2 - c_lo) / 42,
            )
        )
    table(
        "external_pain_bounds.csv",
        pd.DataFrame(
            limits,
            columns=[
                "quartiles",
                "rounding_band",
                "peng_min_of_40",
                "peng_max_of_40",
                "fentanyl_min_of_41",
                "fentanyl_max_of_41",
                "observed_diff_min",
                "observed_diff_max",
                "randomized_diff_min",
                "randomized_diff_max",
            ],
        ),
        write,
    )

    def values_after_section(label, row_label):
        start = next(i for i, row in enumerate(c) if any(label in cell for cell in row))
        section = c[start + 1 :]
        row = next(row for row in section if row[0] == row_label)
        return row[1:3]

    by_label = {r[0]: r[1:3] for r in a}
    recovery = values_after_section("Quality of Recovery 15", "")
    extracted = [
        ("positioning_NRS", *pain[1:3]),
        ("age", *by_label["Age (years)"]),
        (
            "24h_morphine_mg",
            *values_after_section("Total Morphine Requirement", "24th"),
        ),
        ("recovery_QoR15", *recovery),
        ("time_to_spinal_min", *by_label["Spinal Anesthesia Performance Time (min)"]),
    ]
    table(
        "older_trial.csv",
        pd.DataFrame(extracted, columns=["outcome", "peng", "iv_fentanyl"]),
        write,
    )
    stats = [tuple(map(float, value.split(" ± "))) for value in recovery]
    means, sds = np.array(stats).T
    ns = np.array([40, 41])
    v = np.square(sds) / ns
    estimate = means[0] - means[1]
    margin = t.ppf(0.975, v.sum() ** 2 / (v**2 / (ns - 1)).sum()) * np.sqrt(v.sum())
    table(
        "recovery_contrast.csv",
        pd.DataFrame(
            [(estimate, estimate - margin, estimate + margin)],
            columns=["qor15_difference", "welch_low", "welch_high"],
        ),
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    extract(a.cache, a.write)
