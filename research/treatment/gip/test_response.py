"""The pair, not the gene, is the unit of exchange."""

import unittest

import numpy as np

from response import fit, folds, report, validation


class Prediction(unittest.TestCase):
    def test_constant_effect(self):
        a = np.arange(16.0).reshape(8, 2)
        f = report(a, a + np.array([2.0, 0.0]), ((1, 4, 5), (2, 6, 7), (3, 8)))
        active = f.query('test=="all" and method!="zero"')
        np.testing.assert_allclose(active.mean_cosine, 1.0)
        np.testing.assert_allclose(active.relative_sse, 0.0)
        np.testing.assert_allclose(active.flip_tail_over_zero, 2 / 256)

    def test_shrink(self):
        x = np.ones((2, 3))
        d = np.array([[0.0, -1.0, -1.0], [4.0, 1.0, -3.0]])
        z = fit(x, d)(x[:1])
        np.testing.assert_allclose(z[1, 0], [2.0, 0.0, -2.0])
        np.testing.assert_allclose(z[2, 0], [0.0, 0.0, -1.5])
        np.testing.assert_allclose(z[3], z[1])

    def test_linear_ridge(self):
        c = np.array([[-1.0], [1.0]])
        query = np.array([[3.0]])
        got = fit(c, 2 + c)(query)
        self.assertAlmostEqual(got[3, 0, 0], 4.0)

    def test_input_isolation(self):
        g = np.random.default_rng(44)
        c = g.normal(size=(8, 10))
        d = g.normal(size=(8, 10))
        split = folds(8, ((1, 4, 5), (2, 6, 7), (3, 8)))
        a, b = validation(c, d, split)
        change = d.copy()
        change[3:5] += 24.0
        x, y = validation(c, change, split)
        np.testing.assert_allclose(x[0], a[0])
        np.testing.assert_allclose(y[0], b[0])
        self.assertFalse(np.allclose(x[1], a[1]))


if __name__ == "__main__":
    unittest.main()
