"""Reference-free tests for the donor analysis."""

import unittest

import numpy as np
import pandas as pd

from compare import donor_scores
from counts import scores, strongest
from pairwise import allocations, curve, fixed, holm, loo, pair_weights


class Patient(unittest.TestCase):
    def test_rank(self):
        p = allocations(12, 5)
        self.assertEqual(p.shape, (792, 12))
        y = p[0]
        score = fixed(y, p)
        self.assertEqual(score[0], 1.0)
        self.assertEqual((score >= 1.0).sum(), 1)
        np.testing.assert_allclose(fixed(np.zeros(12), p), 0.5)
        self.assertEqual(fixed(-y, p)[0], 0.0)
        np.testing.assert_allclose(holm([0.04, 0.01, 0.03]), [0.06, 0.03, 0.06])

    def test_ridge_labels(self):
        p = allocations(8, 4)
        x = np.c_[p[0], np.ones(8), p[0]]
        pred = loo(x, p)
        self.assertEqual(pred[0], 1)
        self.assertEqual(pred[-1], 1)
        np.testing.assert_allclose(loo(np.ones((8, 3)), p), 0.5)
        np.testing.assert_allclose(curve(x, p[0], 1, repeats=1), 1)
        for frac in [0.5, 0.75]:
            np.testing.assert_allclose(curve(x, p[0], frac, repeats=2), 1)

    def test_kernel_with_intercept(self):
        rng = np.random.default_rng(7)
        x = rng.normal(size=(8, 5))
        y = np.r_[np.ones(3), np.zeros(5)]
        ids = np.array([0, 2, 3, 4, 6, 7])
        w = pair_weights(x, ids, 1, 5)
        z = (x - x[ids].mean(axis=0)) / x[ids].std(axis=0)
        b = np.linalg.solve(
            z[ids].T @ z[ids] + 5 * np.eye(5), z[ids].T @ (y[ids] - y[ids].mean())
        )
        self.assertAlmostEqual(w @ y[ids], (z[1] - z[5]) @ b)
        self.assertAlmostEqual(w.sum(), 0.0)

    def test_filter_boundaries_and_ties(self):
        genes = ["MT-A", *[f"g{k}" for k in range(2501)]]
        raw = np.zeros((6, len(genes)))
        for i, n in enumerate((0, 199, 200, 2500, 2501, 200)):
            raw[i, 1 : 1 + n] = 1
        raw[5, 0] = 51
        self.assertEqual(
            scores(raw, genes)[-1].tolist(), [False, False, True, True, False, False]
        )
        chosen = strongest(np.array([False] + [True] * 6), np.ones(7))
        np.testing.assert_equal(chosen, [1, 2])

    def test_no_test_centering(self):
        ref = np.array([True, True, False, False])
        matrix = pd.DataFrame([[0, 1], [1, 0], [1, 2], [2, 1]], columns=["a", "b"])
        direction = {"test": pd.Series({"a": 1.0, "b": 0.0})}
        x, r = donor_scores(matrix, ref, direction)
        matrix.iloc[-1] = 1000
        y, q = donor_scores(matrix, ref, direction)
        self.assertEqual(x["test"][0], y["test"][0])
        np.testing.assert_allclose(r["test"][:, 0], q["test"][:, 0])


if __name__ == "__main__":
    unittest.main()
