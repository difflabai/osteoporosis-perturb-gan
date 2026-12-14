import unittest
from types import SimpleNamespace

import numpy as np

from original import counts, load, observations, odds, ratio, score


class Readback(unittest.TestCase):
    def test_counts(self):
        self.assertAlmostEqual(counts(2, 4, 1, 5), 4.0)
        self.assertAlmostEqual(counts(0, 4, 1, 5), 1 / 3)
        for args in [(3, 2, 1, 3), (0, 0, 1, 3), (0.5, 2, 3, 4)]:
            with self.assertRaises(ValueError):
                counts(*args)

    def test_types(self):
        self.assertAlmostEqual(odds(0.25, 0.5), 1 / 3)
        self.assertAlmostEqual(
            ratio(
                SimpleNamespace(measure="reported", reported_or=0.72, reported_rr=0.79)
            ),
            0.72,
        )
        self.assertTrue(np.isnan(ratio(SimpleNamespace(measure="by_dose"))))

    def test_shared_control(self):
        t, u = observations()
        self.assertEqual(t.odds_ratio.count(), 7)
        self.assertEqual(len(u), 5)
        a = t.set_index("trial").loc["Chesnut-2000"]
        self.assertAlmostEqual(
            a.odds_ratio, counts(59 + 51 + 61, 273 + 287 + 278, 70, 270)
        )
        self.assertTrue(
            np.isnan(t.loc[t.trial == "Reginster-2001", "odds_ratio"].item())
        )

    def test_no_train_overlap_follows_archive(self):
        v = load()
        o, _ = observations()
        y = v["model"].merge(o, on="trial")
        self.assertEqual(y.train_drugs.tolist(), [9, 9, 9, 8])
        detail, results = score(y, ["hip_change", "hip_v17"], "odds_ratio")
        self.assertTrue(results.measured.eq(3).all())
        self.assertEqual(len(detail), 3)
        self.assertAlmostEqual(results.mae.iloc[0], detail.err_hip_change.abs().mean())
