"""Audit train/test isolation, exact replays and reported denominators."""

import itertools
import math
import unittest

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from sklearn.metrics import roc_auc_score

import evaluate
import external
import neck
import predict
import stability
from source import BASE, GENES, HERE


def demo():
    rng = np.random.default_rng(40)
    d = pd.DataFrame(rng.normal(size=(96, len(BASE))), columns=BASE)
    for gene in GENES:
        d[gene] = rng.integers(0, 3, len(d))
    d.loc[1, "FGF2"] = np.nan
    d["NATION"] = ["BY"] * 48 + ["LT"] * 48
    d["GROUP"] = [0, 1] * 48
    d["lumbar"] = 5.0 * (1 - 2 * d.GROUP) + rng.normal(size=len(d))
    d["PERIOD"] = 18
    return d


class Isolation(unittest.TestCase):
    def test_country_and_labels(self):
        d = demo()
        tr = np.arange(48)
        te = np.arange(48, 96)
        w = predict.priors()
        changed = d.copy()
        changed.loc[te, "GROUP"] = 1 - changed.GROUP.loc[te]
        changed.loc[te, "lumbar"] = 1000.0
        changed["PERIOD"] = -111
        for k in ["BMDL2", "TRENDL", "DELTAL", "FRACT", "NATION"]:
            changed[k] = changed.GROUP
        for target in ["GROUP", "lumbar"]:
            for name in (
                "clinical",
                "clinical_genes",
                "genes",
                "categorical",
                "direct",
                "conditional",
                "separate",
            ):
                x, pa = predict.estimate(d, target, name, tr, te, w)
                y, pb = predict.estimate(changed, target, name, tr, te, w)
                np.testing.assert_array_equal(x, y)
                self.assertEqual(pa, pb)

    def test_held_data_do_not_change_imputation(self):
        d = demo()
        w = predict.priors()
        for design, _, _, a, b in predict.outer(d):
            self.assertFalse(set(a) & set(b))
            if design == "external":
                self.assertFalse(set(d.loc[a, "NATION"]) & set(d.loc[b, "NATION"]))
                changed = d.copy()
                changed.loc[b, BASE + GENES] = 0
                for df in [d, changed]:
                    _, coefs = predict.estimate(df, "GROUP", "clinical_genes", a, b, w)
                    if df is d:
                        reference = coefs
                    else:
                        self.assertEqual(reference, coefs)

    def test_duplicates_grouped_in_refits(self):
        d = demo()
        y = d.GROUP.to_numpy()
        rows = np.repeat(np.arange(48), 2)
        left = []
        for a, b in stability.held_groups(rows, y):
            self.assertFalse(set(a) & set(b))
            left.extend(b)
        self.assertCountEqual(left, rows)

    def test_full_fits_source_only(self):
        z = pd.read_csv(HERE / "coefficients.csv")
        t = z[(z.design == "external") & z.target.eq("GROUP")]
        self.assertEqual(set(t[t.destination == "LT"].train_n), {73})
        self.assertEqual(set(t[t.destination == "BY"].train_n), {128})
        self.assertTrue(
            set(t.feature).isdisjoint(
                {
                    "GROUP",
                    "FRACT",
                    "BMDL2",
                    "BMDF2",
                    "PERIOD",
                    "TRENDL",
                    "PERYR",
                    "NATION",
                }
            )
        )

    def test_allele_flip(self):
        d = demo()
        other = d.copy()
        other.GGPS1 = 2 - other.GGPS1
        w = predict.priors()

        def estimate(z):
            return predict.estimate(
                z, "GROUP", "genes", np.arange(48), np.arange(48, 96), w
            )[0]

        np.testing.assert_allclose(estimate(d), estimate(other), atol=1e-9)


class Outcomes(unittest.TestCase):
    def test_auc_and_ties(self):
        y = np.array([1, 1, 0, 0])
        p = np.array([0.8, 0.3, 0.1, 0.3])
        a, b = evaluate.draws(y)
        point, dist, correct, tied = evaluate.pair_auc(y, p, a, b)
        self.assertEqual((point, correct, tied), (0.875, 3, 1))
        self.assertAlmostEqual(point, dist.mean(), delta=0.01)

    def test_exact_missing_bounds(self):
        p = np.array([0.5, 0.6, 0.2, 0.2, 0.9, 0.5, 0.35])
        y = np.array([1.0, 0.0, 1.0, 0.0, np.nan, np.nan, np.nan])
        possible = [
            roc_auc_score(np.r_[y[:4], list(t)], p)
            for t in itertools.product((0, 1), repeat=3)
        ]
        np.testing.assert_allclose(neck.bounds(y, p), [min(possible), max(possible)])

    def test_external_reconstruction(self):
        a = np.array([16, 18, 5])
        b = np.array([6, 12, 0])
        self.assertAlmostEqual(external.auc(a, b), 354 / 702)
        self.assertAlmostEqual(external.auc(a, b) + external.auc(b, a), 1.0)
        self.assertAlmostEqual(
            external.permutation(np.array([34, 5]), np.array([18, 0])),
            fisher_exact([[34, 5], [18, 0]]).pvalue,
        )
        for row in external.rank_checks(a, b):
            self.assertLessEqual(row["complete_min"], row["auc"])
            self.assertGreaterEqual(row["complete_max"], row["auc"])
            self.assertLess(row["conservative_low"], row["auc"])
            self.assertGreater(row["conservative_high"], row["auc"])

    def test_headline_matches_tables(self):
        z = pd.read_csv(HERE / "classification.csv")
        x = z.query("design=='external' and method=='genes'").set_index("destination")
        for key, row in x.iterrows():
            self.assertAlmostEqual(row.auc, (row.ordered + 0.5 * row.tied) / row.pairs)
            self.assertAlmostEqual(row.gap, row.estimated - row.observed)
            self.assertAlmostEqual(row.auc, {"BY": 0.7774, "LT": 0.8027}[key], places=4)
        d = pd.read_csv(HERE / "decision.csv")
        self.assertFalse(d.groupby("model").met.all().any())
        q = pd.read_csv(HERE / "coding.csv").query("sample=='both'").set_index("coding")
        self.assertTrue(
            math.isclose(
                q.loc["results", "crude_OR"], (24 * 106) / (16 * 55), rel_tol=1e-8
            )
        )
        self.assertTrue(
            math.isclose(
                q.loc["abstract", "crude_OR"], (76 * 2) / (120 * 3), rel_tol=1e-8
            )
        )


if __name__ == "__main__":
    unittest.main()
