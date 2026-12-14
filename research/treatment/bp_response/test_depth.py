"""Invariants for quality matching, weighting and sparse count sampling."""

import unittest

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from compare import donor_scores
from depth import measures, row_sums, strata, thin_counts
from pairwise import fixed
from stress import cpm, evaluate, random_weights


class Testing(unittest.TestCase):
    def test_subsample(self):
        a = csr_matrix([[0, 5, 2, 3], [20, 70, 0, 0], [10, 0, 0, 0]], dtype=np.int32)
        b = thin_counts(a, np.random.default_rng(1), 10)
        self.assertTrue((b.toarray() <= a.toarray()).all())
        np.testing.assert_array_equal(row_sums(b), 10)
        np.testing.assert_array_equal(b.toarray()[0], a.toarray()[0])
        np.testing.assert_array_equal(b.toarray()[-1], [10, 0, 0, 0])
        before = measures(a, pd.Index(["A", "B", "MT-C", "D"]))
        np.testing.assert_allclose(before[0], [10, 3, 0.2])
        np.testing.assert_allclose(before[2], [10, 1, 0])

    def test_shared_cells(self):
        x = np.array([[500.0, 260.0, 0.02]] * 60 + [[350.0, 210.0, 0.1]] * 20)
        y = np.array([[590.0, 260.0, 0.04]] * 45 + [[630.0, 500.0, 0.1]] * 40)
        bins, n, width = strata([x, y])
        self.assertEqual(len(n), 1)
        self.assertEqual(width, 1)
        key = next(iter(n))
        self.assertEqual(n[key], 45)
        self.assertEqual(len(bins[0][key]), 60)
        y[:45, 0] += 100
        _, n, w = strata([x, y])
        self.assertEqual(w, 4)
        self.assertEqual(sum(n.values()), 45)

    def test_threshold(self):
        a = np.arange(1, 25, dtype=float).reshape(6, 4)
        v = cpm(a[None, :, :])
        np.testing.assert_allclose(v, cpm(3 * a[None, :, :]))
        cols = pd.Index(list("ABCD"))
        refs = {"m": pd.Series([0.8, -0.3, 0.2], index=list("CAD"))}
        ref = np.arange(6) < 2
        y = np.array([0, 1, 0, 1])
        observed = evaluate(v, cols, refs, ref, y)
        table = pd.DataFrame(v[0], columns=cols)
        scores, _ = donor_scores(table, ref, refs)
        actual = fixed(scores["m"], y[None, :]).item()
        self.assertEqual(observed["m"], [actual])
        alt = random_weights(table, refs["m"], ref, y, 60)
        self.assertEqual(actual, alt.observed.item())


if __name__ == "__main__":
    unittest.main()
