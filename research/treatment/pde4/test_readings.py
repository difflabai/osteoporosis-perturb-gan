"""Bounds for figure reading and interpretation of cell-count changes."""

import unittest
from itertools import product

import numpy as np

from readings import bound, ratio


class Reading(unittest.TestCase):
    def test_bounds(self):
        x = bound(ratio(67, 85), ratio(48, 85))
        vals = []
        for a, b, c, d in product([-2, 2], repeat=4):
            vals.append(((67 + a) / (85 + b)) / ((48 + c) / (85 + d)))
        self.assertAlmostEqual(x["adjusted_low"], min(vals))
        self.assertAlmostEqual(x["adjusted_high"], max(vals))
        self.assertGreater(x["adjusted_low"], 1)
        self.assertEqual(x["outcome"], "fail")

    def test_relative_to_total(self):
        self.assertEqual(bound(ratio(25, 100), ratio(40, 100))["outcome"], "fail")
        self.assertEqual(bound(ratio(50, 100), ratio(100, 100))["outcome"], "pass")
        self.assertEqual(bound(ratio(80, 100), ratio(100, 100))["outcome"], "unknown")
        self.assertEqual(bound(ratio(64, 100, 0), ratio(80, 100, 0))["outcome"], "pass")

    def test_conflicting_or_zero_scale(self):
        with self.assertRaises(ValueError):
            ratio(5, 1)
        with self.assertRaises(ValueError):
            bound(np.array([1, 1.1, 1.2]), ratio(90, 90))
        with self.assertRaises(ValueError):
            ratio(1, 0, 0)


if __name__ == "__main__":
    unittest.main()
