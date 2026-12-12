"""Small, synthetic checks without any trial records."""

import unittest

import numpy as np
from scipy.stats import ttest_ind

from sensitivity import alternate, remainder
from trial import check, holm, interval, leave_out, overlap, predict


class TrialAnalysis(unittest.TestCase):
    def test_signs(self):
        a = np.array([1.0, 2.0, 3.0, 4.0])
        b = np.array([2.0, 3.0, 6.0, 7.0, 8.0])
        result = interval([a, b], [-1, 1])
        reference = ttest_ind(b, a, equal_var=False)
        self.assertAlmostEqual(result["p"], reference.pvalue)
        self.assertAlmostEqual(result["df"], reference.df)
        self.assertAlmostEqual(result["estimate"], b.mean() - a.mean())
        self.assertAlmostEqual(check((a, b), (a + 2, b + 8))["estimate"], -6.0)

    def test_leave_out(self):
        cells = tuple(np.arange(k, k + 5, dtype=float) for k in (0, 20, 40, 50))
        seen = []
        for j, y, train in leave_out(cells):
            self.assertEqual(sum(map(len, train)), 19)
            self.assertNotIn(y, np.concatenate(train))
            seen.append(y)
        self.assertEqual(len(set(seen)), 20)
        np.testing.assert_allclose(predict(cells, 0, 1), [12.0, 19.5, 20.75, 22.0])
        np.testing.assert_allclose(predict(cells, 1, 0), [47.0, 39.5, 40.75, 42.0])

    def test_adjust(self):
        np.testing.assert_allclose(
            holm([0.03, 0.003, 0.01, 0.8]), [0.06, 0.012, 0.03, 0.8]
        )

    def test_values_without_ids(self):
        a = np.array([1.0, 2.0, 2.0, 3.0])
        b = np.array([1.0, 2.0, 3.0, 3.0])
        self.assertEqual(overlap(a, b, 0.0), 3)
        np.testing.assert_array_equal(
            remainder(a, np.array([3.0, 2.0]), 0.0), [1.0, 2.0]
        )
        self.assertAlmostEqual(alternate(25.0), 20.0)


if __name__ == "__main__":
    unittest.main()
