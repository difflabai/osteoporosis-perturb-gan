"""Tests of sample joins, estimates and within-person turnover comparisons."""

import unittest

import numpy as np
import pandas as pd

from datasets_geo import align
from measure import compare, draw_indices, projection, stats
from reference import PRIMARY
from turnover import evaluate


class HumanData(unittest.TestCase):
    def test_columns_and_gene_symbols(self):
        frame = pd.DataFrame(
            {
                "symbol": ["one", "one", "two"],
                **{str(i): 0 for i in range(5)},
                "B": [10, 0, 0],
                "A": [0, 0, 10],
            }
        )
        g = pd.Series([0, 1], index=["A", "B"])
        x, y = align(frame, g, "symbol")
        np.testing.assert_array_equal(y, [0, 1])
        np.testing.assert_allclose(x["one"], [0, np.log1p(10000) / 2])
        np.testing.assert_allclose(x["two"], [np.log1p(10000), 0])
        with self.assertRaises(ValueError):
            align(frame, g.rename(index={"B": "C"}), "symbol")
        frame.loc[0, "A"] = 0.5
        with self.assertRaises(ValueError):
            align(frame, g, "symbol")

    def test_direction_is_fixed(self):
        names = list(range(5001))
        x = pd.DataFrame(np.zeros((4, len(names))), columns=names)
        x[0] = [0, 2, 4, 6]
        v = pd.DataFrame({PRIMARY: [2.0, *([0.0] * 5000)]})
        score, n = projection(x, v)
        self.assertEqual(n, len(names))
        self.assertEqual(score[PRIMARY].tolist(), [0, 2, 4, 6])
        x.loc[3, :] += 175
        self.assertEqual(projection(x, v)[0][PRIMARY][:3].tolist(), [0, 2, 4])
        with self.assertRaises(ValueError):
            projection(x, v * 0)

    def test_half_tie(self):
        # Both active comparisons with 2 tie, both comparisons with 4 are lower.
        x = np.array([[2.0, 4.0]])
        y = np.array([[2.0, 2.0]])
        d, g, p = stats(x, y)[0]
        self.assertEqual(p, 0.75)
        self.assertEqual(d, -1)
        self.assertLess(g, 0)
        self.assertEqual(stats(y, x)[0, 2], 0.25)
        self.assertTrue(np.isnan(stats(y, y)[0, 1]))

    def test_paired_advantage(self):
        y = np.array([0, 1] * 10)
        a = np.arange(20)
        table = pd.DataFrame({PRIMARY: a, "resorption": 2 * a + 7})
        rows, gain = compare(table, y, draw_indices(y, 91))
        self.assertEqual(len(rows), 2)
        self.assertEqual(gain.gain.iloc[0], 0)
        self.assertEqual(gain.high.iloc[0], 0)
        self.assertFalse(gain.cleared.iloc[0])
        with self.assertRaises(ValueError):
            compare(table, y, draw_indices(1 - y, 91))

    def test_marker_change(self):
        y = np.array([0, 1] * 6)
        x = np.ones((12, 4))
        z = np.tile([1.0, 1.0, 1.0, 1.0], (12, 1))
        z[y == 1] = [0.3, 0.6, 1.15, 0.8]
        a = 100 * (z - 1)
        a[0, 3] += 0.7
        check, tab = evaluate(y, x, z, a)
        self.assertEqual(check["over_0.01_pp"].sum(), 1)
        self.assertEqual(check.over_one_pp.sum(), 0)
        self.assertEqual(
            tab.loc[tab.endpoint == "CTX down PINP up", "treatment_count"].tolist(),
            [6, 6],
        )
        self.assertEqual(
            tab.loc[tab.endpoint == "both down", "treatment_count"].tolist(), [0, 0]
        )


if __name__ == "__main__":
    unittest.main()
