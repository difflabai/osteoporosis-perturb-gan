import unittest

import numpy as np
import pandas as pd

from erosion import HERE, bound, classify, concordance, pairs


class Readings(unittest.TestCase):
    def test_common_zero(self):
        t = dict(bound(120, [20, 70, 15], [2] * 3))
        self.assertAlmostEqual(t["agonist_low"], 46)
        self.assertAlmostEqual(t["agonist_high"], 54)
        self.assertLess(t["combination_drop_pct"], 0)

    def test_border(self):
        self.assertEqual(classify(19, 20, 20), "unknown")
        self.assertEqual(classify(20, 25, 20), "pass")
        self.assertEqual(classify(15, 19.999, 20), "fail")

    def test_pairs(self):
        pts = [[(1, 3), (2, 7)], [(2, 4), (1, 9)]]
        self.assertEqual(pairs(pts, [[2, 2], [2, 2]], 0, 1), [0, 1, 2, 2])
        with self.assertRaises(ValueError):
            pairs([pts[0], pts[1][:1]], [[0, 0], [0]], 0, 1)

    def test_half_ties(self):
        t = np.arange(4)
        for scores, k in [
            (t, 6),
            (-t, 0),
            (np.zeros(4), 3),
            (np.array([2, 2, 3, 4]), 5.5),
        ]:
            self.assertEqual(concordance(scores, t), k)

    def test_complete(self):
        s = pd.read_csv(HERE / "order.csv")
        self.assertEqual(len(s), 3 * (9 * 6 + 3))
        self.assertEqual(s.hit.unique().tolist(), ["pass"])
        self.assertEqual(
            len(pd.read_csv(HERE / "digitized.csv").query("measure=='erosion'")), 45
        )
        for _, f in s.groupby("source"):
            actual = f.query("check=='full' and unique_best")
            self.assertEqual(actual.rule.tolist(), ["v17"])
            self.assertEqual(actual.correct.iloc[0], 4)
            self.assertEqual(actual.permutations_ge.iloc[0], 9)
            self.assertEqual(len(f.query("rule=='v17' and not unique_best")), 1)
