"""Tests of mobility outcomes and the prespecified follow-up rule."""

import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import blood_pressure_mobility as m
require_local(m)


def fixture():
    return pd.DataFrame(
        {
            "fracture": [0, 0, 0, 0, 0, 0, 1],
            "WLKLIM1": [2, 2, 1, 1, 1, 2, 2],
            "WLKLIM3": [2, 1, 1, 2, 1, -1, 1],
            "STPDIF1": [-1, -1, 1, 2, 1, -1, -1],
            "STPDIF3": [-1, 2, 3, -1, -1, -1, 3],
            "WLKDIF1": [-1, -1, 2, 1, 1, -1, -1],
            "WLKDIF3": [-1, 4, 1, -1, 1, -1, 3],
            "year": [2015, 2018, 2013, 2020, 2016, 2014, 2012],
            "combo": [False, False, True, False, True, True, False],
        }
    )


class TestMobility(unittest.TestCase):
    def test_screening(self):
        v = fixture()
        risk, y = m.endpoints(v, "three_blocks")
        self.assertEqual(list(risk), [True, True, False, True, True, True, False])
        self.assertEqual(list(y.dropna()), [False, True, False, False, False, True])
        a, b = m.endpoints(v, "screen")
        self.assertEqual(list(a), [True, True, False, False, False, True, False])
        self.assertTrue(b.isna().equals(v.WLKLIM3.eq(-1)))
        self.assertRaises(ValueError, m.endpoints, v, "other")

    def test_stairs(self):
        v = fixture()
        a, y = m.endpoints(v, "severe_stairs")
        b, z = m.endpoints(v, "walking_at_start")
        self.assertEqual(list(a), [True, True, True, False, True, True, False])
        self.assertEqual(list(b), [True, True, False, False, True, True, False])
        self.assertFalse(y[1])
        self.assertTrue(z[1])
        self.assertTrue(y[2])
        self.assertTrue(pd.isna(y[4]))
        self.assertEqual(len(m.keep(v, "separate")), 4)
        self.assertEqual(len(m.keep(v, "early")), 4)
        self.assertEqual(len(m.keep(v, "late")), 3)

    def test_multiplicity(self):
        q = pd.DataFrame(
            {
                "decision": ["comparable", "comparable", "few outcomes"],
                "p": [0.011, 0.02, ""],
            }
        )
        np.testing.assert_allclose(m.adjust(q), [0.033, 0.04, np.nan])
        q.loc[0, "p"] = np.nan
        self.assertRaises(ValueError, m.adjust, q)

    def test_requirement(self):
        u = pd.DataFrame(
            {
                "task": m.TESTS,
                "difference": 1.0,
                "holm_16": 0.4,
                "decision": "comparable",
            }
        )
        v = pd.DataFrame([{"usable": 16, "tried": 16, "reversed": 0}])
        u.loc[u.task.eq("lifting"), "holm_16"] = 0.001
        self.assertFalse(m.criterion(u, v, 1)["follow_up"])
        u.loc[u.task.eq("standing"), "holm_16"] = 0.01
        self.assertTrue(m.criterion(u, v, 1)["follow_up"])
        self.assertFalse(m.criterion(u, v.assign(reversed=1), 1)["follow_up"])
        u.loc[u.task.eq("late"), "decision"] = "few outcomes"
        self.assertFalse(m.criterion(u, v, 1)["follow_up"])
        self.assertRaises(ValueError, m.criterion, u.iloc[1:], v, 1)

    @unittest.skipUnless(m.LOCK.exists(), "Waiting on aggregates")
    def test_saved(self):
        results = m.frozen()
        self.assertEqual(list(results["mobility_tasks"].task), list(m.TESTS))
        self.assertEqual(len(results["mobility_multiple"]), 225)
        self.assertEqual(len(results["mobility_panels"]), 1)
        self.assertEqual(len(results["mobility_weights"]), 5)
        for frame in results.values():
            self.assertFalse(
                set(frame)
                & set(
                    m.files.KEY
                    + m.fx.exams.CLUSTER
                    + ["year", "drug", "age", "companions", "combo"]
                )
            )
        v = results["mobility_tasks"]
        self.assertTrue(v.holm_16.eq("").equals(v.decision.ne("comparable")))
        d = m.families(m.br.frozen())
        self.assertEqual(len(d), 225)
        self.assertTrue(d.together.isna().equals(d.decision.ne("comparable")))
