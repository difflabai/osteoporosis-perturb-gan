"""Check the prespecified scope, missing answers, multiplicity and weighted influence."""

import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports

with local_imports():
    import diabetes_mobility as b


def fixture():
    t = pd.DataFrame(
        {
            "year": [2018, 2018, 2019, 2019, 2020, 2022],
            "WLKLIM1": [2, 2, 2, 1, -7, 2],
            "WLKLIM3": [1, 2, -1, 1, 1, 1],
            "STPDIF1": [-1, -1, -1, 3, -1, -1],
            "STPDIF3": [2, -1, -1, 3, 2, 4],
            "DFWLKC2": [2, 2, 1, -1, 1, 2],
            "DFWLKC4": [1, -8, 2, 2, 2, 2],
            "fracture": [0, 1, 0, 0, 0, 0],
        }
    )
    return t


class Audit(unittest.TestCase):
    def test_rule(self):
        v = fixture()
        for t in ("single", "again", "late", "bone"):
            actual = b.endpoints(v, t)
            for left, right in zip(actual, b.ORIGINAL(v, "stairs"), strict=True):
                pd.testing.assert_series_equal(left, right, check_names=False)
        eligible, y = b.endpoints(v, "any_fracture")
        self.assertEqual(eligible.tolist(), [True, True, True, False, False, True])
        self.assertEqual(y.loc[[0, 1, 5]].tolist(), [True, False, True])
        self.assertTrue(pd.isna(y[2]))
        self.assertFalse(b.endpoints(v, "severe_steps")[1][0])
        self.assertTrue(b.endpoints(v, "severe_steps")[1][5])

    def test_alternate_question(self):
        v = fixture()
        risk, y = b.endpoints(v, "serious")
        self.assertEqual(risk.tolist(), [True, False, False, False, False, True])
        self.assertTrue(pd.isna(y[1]))
        self.assertTrue(y[0])
        self.assertFalse(y[5])
        with self.assertRaises(ValueError):
            b.endpoints(v, "later")
        self.assertEqual(set(b.restrict(v, "early").index), {0, 1})
        self.assertEqual(set(b.restrict(v, "late").index), {2, 3, 4, 5})

    def test_unavailable_stays_in_family(self):
        q = pd.DataFrame(
            {
                "p": [0.012, "", 0.034],
                "decision": ["comparable", "few people", "comparable"],
            }
        )
        np.testing.assert_allclose(b.correct(q), [0.036, np.nan, 0.068])
        q.loc[0, "p"] = ""
        with self.assertRaises(ValueError):
            b.correct(q)

    def test_posthoc_rule(self):
        w = pd.DataFrame(
            [
                {
                    "kind": "pair",
                    "method": "full",
                    "difference": 8.0,
                    "first_largest_event_pct": 10.0,
                    "second_largest_event_pct": 10.0,
                }
            ]
        )
        f = pd.DataFrame(
            [
                {
                    "kind": "pair",
                    "study": "osteo",
                    "check": "stairs",
                    "all_projects": 0.04,
                }
            ]
        )
        y = pd.DataFrame([{"kind": "pair", "stable": True}])
        t = pd.DataFrame(
            {
                "kind": "pair",
                "check": ["mile", "blocks", "standing"],
                "difference": [-1.0, 3.0, 4.0],
                "holm": [0.01, 0.01, 0.6],
            }
        )
        self.assertTrue(b.check_result("pair", t, f, w, y)["advance"])
        t.loc[1, "holm"] = 0.5
        self.assertFalse(b.check_result("pair", t, f, w, y)["advance"])
        t.loc[1, "holm"] = 0.001
        w.loc[0, "second_largest_event_pct"] = 20.0
        self.assertFalse(b.check_result("pair", t, f, w, y)["advance"])
        with self.assertRaises(ValueError):
            b.check_result("pair", t.iloc[:2], f, w, y)

    @unittest.skipUnless(b.LOCK.exists(), "Run the mobility check")
    def test_saved(self):
        b.frozen()
        tables = {name: pd.read_csv(b.P / (name + ".csv")) for name in b.OUT}
        self.assertEqual([len(tables[k]) for k in b.OUT], [42, 38, 10, 2, 2])
        t = tables["mobility_detail"]
        for v in tables.values():
            self.assertFalse(
                set(v.columns).intersection(
                    b.m.KEY + ["SDMVSTRA", "SDMVPSU", "age", "year"]
                )
            )
        for key in ("difference", "p", "low", "high", "holm"):
            self.assertTrue(
                t.loc[t.decision.ne("comparable"), key].fillna("").eq("").all()
            )
        for r in tables["mobility_decision"].to_dict("records"):
            self.assertEqual(
                b.check_result(
                    r["kind"],
                    t,
                    tables["mobility_family"],
                    tables["mobility_weights"],
                    tables["mobility_influence"],
                ),
                r,
            )


if __name__ == "__main__":
    unittest.main()
