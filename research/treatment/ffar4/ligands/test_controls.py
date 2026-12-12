"""Checks for limits, aggregation and same-component selection."""

import unittest

import numpy as np
import pandas as pd

from evaluate import NO, UNKNOWN, YES, agree, classify, gains, joint, patent
from rank import parent, training


class Tests(unittest.TestCase):
    def test_bounds(self):
        for limit in ("=", "<", "<="):
            self.assertEqual(classify(limit, 300, 300), YES)
        self.assertEqual(classify(">=", 300, 300), UNKNOWN)
        self.assertEqual(classify(">", 300, 300), NO)
        self.assertEqual(classify("<", 100000, 300), UNKNOWN)
        self.assertEqual(classify("<", 100000, 3000, False), UNKNOWN)
        self.assertEqual(classify(">", 3000, 3000, False), YES)
        self.assertEqual(classify("<=", 3000, 3000, False), UNKNOWN)
        self.assertEqual(classify("<", 3000, 3000, False), NO)
        self.assertEqual(classify("=", np.nan, 300), UNKNOWN)

    def test_aggregation(self):
        self.assertEqual(agree([NO, YES]), UNKNOWN)
        self.assertEqual(agree([NO, UNKNOWN]), UNKNOWN)
        self.assertEqual(agree([YES, YES]), YES)
        self.assertEqual(agree([]), UNKNOWN)
        self.assertEqual(joint(UNKNOWN, NO), NO)
        self.assertEqual(joint(UNKNOWN, YES), UNKNOWN)
        self.assertEqual(joint(YES, YES), YES)

    def test_connections(self):
        a = parent("FC(Cl)Br")[0]
        self.assertEqual(a, parent("F[C@H](Cl)Br")[0])
        self.assertEqual(parent("CC(=O)O"), parent("[Na+].CC(=O)[O-]"))

    def test_paper_weight(self):
        d = pd.DataFrame(
            {
                "key": ["K"] * 5,
                "year": 2019,
                "paper": [1, 1, 1, 2, 3],
                "target": "R",
                "relation": ["="] * 4 + [">"],
                "eligible": True,
                "nM": [1, 1, 1, 100, 1],
                "id": "I",
                "smiles": "CC",
            }
        )
        self.assertAlmostEqual(training(d).log_nM.item(), 1.0)

    def test_patent(self):
        d = pd.DataFrame(
            {
                "study": "calcium",
                "same_id4": True,
                "measured4": ["=1100", "=11000", "<200 | <200", ">20000"],
            }
        )
        self.assertEqual(patent(d).primary.tolist(), [UNKNOWN, NO, YES, NO])

    def test_one_series(self):
        d = pd.DataFrame(
            {
                "cluster": [0] * 10,
                "primary": [YES] * 5 + [NO] * 5,
                "ridge_rank": range(1, 11),
                "knn_rank": range(10, 0, -1),
            }
        )
        x = gains(d, "knn")
        self.assertFalse(x["gain_pass"])
        self.assertTrue(np.isnan(x["lower"]))


if __name__ == "__main__":
    unittest.main()
