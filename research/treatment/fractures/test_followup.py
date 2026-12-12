import unittest

import numpy as np
import pandas as pd

from followup import combine, measures, number, subsets


class TableTest(unittest.TestCase):
    def test_no_invented_effects(self):
        self.assertTrue(np.isnan(number("—")))
        self.assertTrue(np.isnan(number("")))
        self.assertEqual(number("0.8 (0.75–0.99)"), 0.8)
        for bad in ("0", "1.4x4", "-1", "1.2 (1-1"):
            with self.assertRaises(ValueError):
                number(bad)

    def test_unreported(self):
        x = pd.DataFrame(
            {
                "ratio": [np.nan, 1.0, 0.5],
                "pred": [0.5, 0.75, 0.25],
                "extrapolated": [False] * 3,
                "trial": list("xyz"),
                "drug": list("abc"),
            }
        )
        a = measures(x, ["pred"]).iloc[0]
        self.assertEqual((a.comparisons, a.eligible, a.pairs), (2, 3, 1))
        self.assertAlmostEqual(a.mae, -0.5 * np.log(0.75 * 0.5))
        self.assertEqual(a.concordance, 1)
        self.assertTrue(np.isnan(measures(x.iloc[:2], ["pred"]).iloc[0].concordance))

    def test_repeated_drug(self):
        x = pd.DataFrame(
            {
                "ratio": [1.0, 1.0, 1.0],
                "pred": [0.5, 0.5, 1.0],
                "extrapolated": [False] * 3,
                "trial": list("xyz"),
                "drug": list("aab"),
            }
        )
        self.assertAlmostEqual(measures(x, ["pred"]).iloc[0].mae, -0.5 * np.log(0.5))

    def test_identity_includes_sample(self):
        p = pd.DataFrame(
            {
                "trial": ["a", "a"],
                "sample": ["other", "update"],
                "drug": ["b", "b"],
                "endpoint": ["all", "all"],
                "comparison": ["d", "e"],
            }
        )
        a = combine(
            p, p.assign(group="sequence", ratio=[0.8, 0.95]).drop(columns="comparison")
        )
        self.assertEqual(len(a), 2)
        self.assertTrue(a.comparison_kind.eq("sequence").all())
        self.assertEqual(
            dict(subsets(a, "clinical"))["updated_sequence"].ratio.iloc[0], 0.95
        )
        with self.assertRaises(ValueError):
            combine(p, a.assign(endpoint="vertebral").drop(columns="comparison"))


if __name__ == "__main__":
    unittest.main()
