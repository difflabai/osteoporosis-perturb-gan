"""No drug-response data needed to test the joins and ranking."""

import hashlib
import sys
import unittest

import numpy as np
import pandas as pd

from exposure import intervals, joins
from model.response import (
    HUMAN,
    KEYS,
    NAMES,
    PRIMARY,
    SEEDS,
    SHARED,
    allocate,
    identify,
    order,
)


class Tests(unittest.TestCase):
    def test_units(self):
        a, m, b = intervals(460.5, 40, 0.32)
        self.assertAlmostEqual(m, 0.32)
        self.assertAlmostEqual(a * b, m * m)
        self.assertLess(a, m)
        with self.assertRaises(ValueError):
            intervals(460.5, 0, 1.1)

    def test_conditional_free_fraction(self):
        _pk, ratios = joins(
            pd.DataFrame(
                [{"study": "x", "measure": "average", "ng_ml": 460.5, "gcv_pct": 0}]
            )
        )
        primary = ratios[ratios.free_fraction == 0.32].set_index("nominal_uM")
        self.assertEqual(primary.within_gm.tolist(), [True, False, False])
        self.assertAlmostEqual(primary.at[10.0, "max_fraction_in_medium"], 0.032)

    def test_ties(self):
        ss = {k: 0.0 for k in HUMAN}
        rank = [t["key"] for t in order(ss)]
        self.assertEqual(
            rank, sorted(HUMAN, key=lambda k: hashlib.sha256(k.encode()).hexdigest())
        )
        ss[rank[-1]] = 1e-13
        self.assertEqual(order(ss)[0]["key"], rank[0])
        ss[rank[-1]] = 1e-9
        self.assertEqual(order(ss)[0]["key"], rank[-1])

    def test_panel(self):
        with self.assertRaises(ValueError):
            order({k: 0.0 for k in KEYS})
        with self.assertRaises(ValueError):
            order({k: np.nan for k in HUMAN})

    def test_challenge_excluded(self):
        table = pd.DataFrame(
            [
                {"rule": r, "check": "full", "key": k, "score": v}
                for r in set(NAMES) - {"low", "high", "tie"}
                for v, k in enumerate(KEYS)
            ]
        )
        ranks, extra, picks = allocate(table)
        self.assertEqual(picks[NAMES[PRIMARY]], HUMAN[-1:-3:-1])
        self.assertEqual(picks[NAMES["low"]], HUMAN[:2])
        self.assertTrue(set(extra.key).isdisjoint(ranks.key))
        with self.assertRaises(ValueError):
            allocate(pd.concat([table, table.iloc[[0]]]))

    def test_seed_identification(self):
        sys.path.insert(0, str(SHARED))
        x = pd.DataFrame(np.eye(8), columns=KEYS)
        data = {s: x for s in SEEDS}
        self.assertTrue(identify({"p": data}).correct.all())
        data = {s: x * 0 for s in SEEDS}
        self.assertFalse(identify({"p": data}).correct.any())


if __name__ == "__main__":
    unittest.main()
