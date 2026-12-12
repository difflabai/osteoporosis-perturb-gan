"""Checks on figure interpretation and recovery of marker signs."""

import unittest

import numpy as np
import pandas as pd

from agreement import analyze, compare, references
from bars import HERE, MARKERS, changes, gate, line, ticks


def make():
    return pd.DataFrame(
        [
            {
                "panel": "X",
                "measurement": name,
                "um": d,
                "estimate": v,
                "lower": v - 0.01,
                "upper": v + 0.01,
            }
            for name, vals in {
                "TRAP_count": [100, 90, 75, 74],
                "stimulated_metabolic": [30, 25, 27, 30],
            }.items()
            for d, v in zip([0, 0.1, 1, 10], vals, strict=True)
        ]
    )


class Test(unittest.TestCase):
    def test_axis(self):
        im = np.full((90, 40), 255, dtype=np.uint8)
        im[[10, 40, 70], :] = 0
        loc, m, c, e = ticks(im, 20, [11, 39, 71], [4, 2, 0])
        self.assertEqual(loc, [10, 40, 70])
        self.assertAlmostEqual(m * 25 + c, 3.0)
        self.assertLess(e, 0.001)
        with self.assertRaises(ValueError):
            line(im, 0, 10, 25)

    def test_break(self):
        t = pd.read_csv(HERE / "calibration.csv")
        self.assertEqual(set(t.loc[t.region.eq("upper"), "panel"]), {"2B", "2I"})
        self.assertLess(t.max_error_px.max(), 2.0)
        x = pd.read_csv(HERE / "height.csv")
        self.assertEqual(len(x), 60)
        self.assertTrue(x.loc[x.region == "upper", "um"].le(0.1).all())
        self.assertEqual(x.region.eq("upper").sum(), 4)

    def test_ratio_and_gate(self):
        d = changes(make())
        self.assertTrue(
            d.minimum.lt(d.relative).all() and d.maximum.gt(d.relative).all()
        )
        g = gate(d)
        np.testing.assert_allclose(g.fraction_fewer, [0.1, 0.25, 0.26])
        self.assertEqual(g.viability_pass.tolist(), [False, True, True])
        self.assertEqual(g.count_pass.tolist(), [False, True, True])
        x = make()
        x.loc[0, "lower"] = 0.0
        with self.assertRaises(ValueError):
            changes(x)

    def test_zero_undefined_and_sign(self):
        x = np.array([[-1, 1, 0, 0], [-1, -1, 0, np.nan]])
        c, a, m, g = compare(x, np.array([-1, -1]))
        np.testing.assert_allclose(c[:2], [1, 0], atol=1e-12)
        self.assertTrue(np.isnan(c[2:]).all())
        self.assertEqual(a.tolist(), [2, 1, 0, 0])
        self.assertEqual(m.tolist(), [2, 2, 0, 0])
        self.assertEqual(g.tolist(), [2, 2, 2, 1])

    def test_measurement(self):
        t = pd.read_csv(HERE / "effect.csv")
        self.assertEqual(len(list(references(0.1, t))), 2)
        self.assertEqual(len(list(references(10, t))), 1)
        t = t.loc[t.um.eq(0.1) & t.measurement.isin(MARKERS)]
        self.assertEqual(len(t), 8)
        self.assertTrue(t.below.all())
        self.assertTrue(t.maximum.lt(1).all())

    def test_replay(self):
        z = pd.read_csv(HERE / "responses.csv")
        d = pd.read_csv(HERE / "effect.csv")
        ref = pd.read_csv(HERE / "baseline.csv").set_index("gene")
        score, q = analyze(z, ref, d)
        self.assertEqual(len(score), 1560)
        subset = q.query(
            "um==.1 and omit==0 and cap==8192 and without=='none' and scale=='fraction'"
        )
        self.assertEqual(
            subset.set_index("profile").hits.to_dict(),
            {"day9": 4, "oc_like": 5, "equal": 7},
        )
        self.assertTrue(q.loc[q.um.eq(0.1), "margin"].dropna().lt(0).all())
        self.assertFalse(q.loc[q.um.eq(0.1), "passes"].any())


if __name__ == "__main__":
    unittest.main()
