"""Check rs2297480 against Table 5 of the Brazilian study, without pooling response definitions."""

import argparse
import hashlib
import math
import re
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2_contingency, fisher_exact

from source import save

SHA = "5896cad71cbf3d7bb69a53904de7fdfcfc4daa00d5ab9c68bd7f10251e70800c"


def brazil(folder):
    raw = (folder / "PMC11172034.1.txt").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA
    text = raw.decode()
    section = text.split("ijms-25-05623-t005_Table 5")[1].split("HWE\t")[0]
    assert "non-responder (n = 18) and responder patients (n = 39)" in section
    assert "OP-R, n (%)\tOP-NR, n (%)" in section
    assert "OP-R (n = 20)\tOP-NR (n = 40)" in text
    counts = {}
    for line in section.splitlines():
        if "\t" not in line:
            continue
        _, k, left, right, *_ = line.split("\t")
        if k in {"A", "C", "AA", "AC", "CC"}:
            x = [int(re.match(r"^\d+", s).group()) for s in (left, right)]
            if k in counts:
                assert x == counts[k]
            counts[k] = x
    g = np.array([counts[k] for k in ("AA", "AC", "CC")]).T
    # The allele counts are a second check on orientation and extraction.
    np.testing.assert_array_equal(2 * g[:, 0] + g[:, 1], counts["A"])
    np.testing.assert_array_equal(2 * g[:, 2] + g[:, 1], counts["C"])
    np.testing.assert_array_equal(g.sum(1), [18, 39])
    return g[1], g[0]


def auc(loss, gain):
    a = np.asarray(loss, dtype=float)
    b = np.asarray(gain, dtype=float)
    assert (a >= 0).all() and (b >= 0).all() and a.sum() > 0 and b.sum() > 0
    return a @ (np.cumsum(b) - b * 0.5) / (a.sum() * b.sum())


def conservative(loss, gain):
    """Joint exact binomial intervals for all nontrivial tail probabilities with a union bound."""
    n = len(loss)
    confidence = 1 - 0.05 / (2 * (n - 1))

    def limits(counts):
        lo, hi = [], []
        for k in range(1, n):
            l, h = binomtest(int(sum(counts[k:])), int(sum(counts))).proportion_ci(
                confidence_level=confidence, method="exact"
            )
            lo.append(l)
            hi.append(h)
        return -np.diff([1, *lo, 0]), -np.diff([1, *hi, 0])

    low1, high1 = limits(loss)
    low0, high0 = limits(gain)
    return auc(low1, high0), auc(high1, low0)


def permutation(loss, gain):
    """Condition on total counts by genotype and by outcome. Enumerate the complete null."""
    rows = np.asarray(loss) + np.asarray(gain)
    n = sum(loss)
    denom = math.comb(int(sum(rows)), int(n))
    extreme = total = 0
    delta = abs(auc(loss, gain) - 0.5)
    for allocation in product(*(range(r + 1) for r in rows)):
        if sum(allocation) != n:
            continue
        ways = math.prod(
            math.comb(int(r), a) for r, a in zip(rows, allocation, strict=True)
        )
        total += ways
        if abs(auc(allocation, rows - allocation) - 0.5) >= delta - 1e-12:
            extreme += ways
    assert total == denom
    return extreme / total


def rank_checks(loss, gain):
    for interpretation, a, b, total in [
        ("column_headings", loss, gain, 40),
        ("caption", gain, loss, 20),
    ]:
        for mode in ["allele_count", "recessive"]:

            def collapse(v, mode=mode):
                return (
                    np.asarray(v)
                    if mode == "allele_count"
                    else np.array([v[0] + v[1], v[2]])
                )

            ca, cb = collapse(a), collapse(b)
            lower, upper = conservative(ca, cb)
            # Exhaust all possible genotypes for the three unresolved members of the 60.
            missing_case = total - sum(a)
            complete = []
            for pattern in product(range(3), repeat=3):
                x = a + np.bincount(pattern[:missing_case], minlength=3)
                y = b + np.bincount(pattern[missing_case:], minlength=3)
                assert x.sum() == total and y.sum() == 60 - total
                complete.append(auc(collapse(x), collapse(y)))
            yield {
                "interpretation": interpretation,
                "rule": mode,
                "nonresponse": sum(a),
                "response": sum(b),
                "auc": auc(ca, cb),
                "conservative_low": lower,
                "conservative_high": upper,
                "exact_p": permutation(ca, cb),
                "complete_min": min(complete),
                "complete_max": max(complete),
            }


def main(folder, write):
    a, b = brazil(folder)
    rows = pd.DataFrame(rank_checks(a, b))
    x = pd.DataFrame({"genotype": ["AA", "AC", "CC"], "OP_R": b, "OP_NR": a})
    t = np.array([[a[2], a[:2].sum()], [b[2], b[:2].sum()]])
    vals = pd.DataFrame(
        [
            ("reported", 0.045),
            ("fisher", fisher_exact(t).pvalue),
            ("pearson", chi2_contingency(t, correction=False).pvalue),
            (
                "likelihood_ratio",
                chi2_contingency(t, correction=False, lambda_="log-likelihood").pvalue,
            ),
        ],
        columns=["test", "p"],
    )
    save("brazil.csv", x, write)
    save("external.csv", rows, write)
    save("recessive.csv", vals, write)
    print(rows.round(4).to_string(index=False))
    print(vals.round(4).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    main(a.folder, a.write)
