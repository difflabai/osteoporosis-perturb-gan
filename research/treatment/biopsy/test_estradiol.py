"""Check family exclusion, ordered input extension and paired biopsy comparisons."""

import unittest

import numpy as np
import pandas as pd

from estradiol import FAMILY, KEY, assignment, insert
from measure import draw_indices
from tissue import BLIND, CONTEXT, MODEL, compare, difference, metrics, unit


class Extrapolate(unittest.TestCase):
    def test_append(self):
        t = pd.DataFrame(
            {
                "key": ["CHEMBL1", "CHEMBL14", "CHEMBL27", "CHEMBL32"],
                "family": ["a", FAMILY, "x", "a"],
                "test": [False, False, True, False],
            }
        )
        u = pd.DataFrame({"key": [KEY], "family": [FAMILY], "test": [False]})
        x = {"assay": np.ones((3, 4, 2)), "direct": np.ones((4, 6))}
        a = {"assay": np.zeros((3, 1, 2)), "direct": np.zeros((1, 6))}
        q, z = insert(t, x, u, a)
        tr, te = assignment(q)
        self.assertEqual(q.iloc[te[0]].key, KEY)
        self.assertEqual(q.iloc[tr].key.tolist(), ["CHEMBL1", "CHEMBL32"])
        self.assertEqual(
            q.key.tolist(), ["CHEMBL1", KEY, "CHEMBL14", "CHEMBL27", "CHEMBL32"]
        )
        np.testing.assert_array_equal(z["assay"][:, 1, :], 0)
        np.testing.assert_array_equal(z["direct"][1], 0)
        with self.assertRaises(ValueError):
            insert(q, z, u, a)
        with self.assertRaises(ValueError):
            assignment(q.assign(family="a"))

    def test_order(self):
        x = np.array([[3, 2, 1], [0, 1, 2], [4, 2, 0], [1, 1, 3], [1, 0, 3]], float)
        y = np.array([0, 1, 0, 1, 1])
        draw = draw_indices(y, repeats=11)
        shifts = difference(x, y, draw)
        np.testing.assert_allclose(shifts[0], x[y == 1].mean(0) - x[y == 0].mean(0))
        for j, (c, t) in enumerate(zip(*draw)):
            np.testing.assert_allclose(shifts[j + 1], x[t].mean(0) - x[c].mean(0))
        correct = metrics(x, y, draw, shifts, shifts[0])
        np.testing.assert_allclose(correct[0], [1, 1, 1])
        np.testing.assert_allclose(
            metrics(x, y, draw, shifts, -shifts[0])[0], [-1, 0, 0]
        )
        self.assertTrue(np.isnan(metrics(x, y, draw, shifts, np.zeros(3))).all())
        self.assertTrue(np.isnan(unit(np.ones((1, 2)))).all())

    def test_gain(self):
        a = ["THP1|" + k for k in BLIND] + [
            "A549|Observed",
            "NPC|Observed",
            "inverse|measured",
            "inverse|ParticleGAN",
            CONTEXT,
        ]
        z = {k: np.zeros(100) for k in a}
        z[MODEL] = np.ones(100) * 0.08
        z["THP1|Training mean"] = np.full(100, np.nan)
        z[CONTEXT] = np.ones(100) * 0.06
        self.assertTrue(compare(z)[1])
        z["NPC|Observed"] = np.ones(100) * 0.06
        self.assertFalse(compare(z)[1])
        z["NPC|Observed"] = np.full(100, np.nan)
        with self.assertRaises(ValueError):
            compare(z)


if __name__ == "__main__":
    unittest.main()
