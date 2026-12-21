"""Protect trial identity, uncertainty and the distinction between injury and low glucose."""

import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports

with local_imports():
    import fall_risk_eval as analysis
    import fall_risk_survey as survey
    from fall_risk_eval import panel, records


class Tests(unittest.TestCase):
    def test_disjoint_arms(self):
        t = panel.groups()
        self.assertEqual(len(t), 15)
        for r in t.itertuples():
            self.assertFalse(set(panel.prep.ids(r.a)) & set(panel.prep.ids(r.b)))
        self.assertEqual(t.loc[t.trial.eq("NCT01794143"), "a"].item(), "3")

    def test_matrix(self):
        q = records.frozen()
        self.assertEqual(q[q.severity.eq("other")].shape[0], 30)
        self.assertEqual(q.groupby(["severity", "term"]).size().min(), 15)
        self.assertFalse(q.term.str.startswith("EG").any())
        self.assertFalse(q.duplicated(["trial", "severity", "term"]).any())
        self.assertTrue(
            q.loc[~q.status.eq("complete"), ["a", "b", "m", "n"]].eq("").all().all()
        )

    def test_bad_denominators(self):
        q = records.frozen()
        row = q[
            (q.trial == "NCT00701090")
            & (q.term == "Hypoglycaemia")
            & (q.severity == "other")
        ].iloc[0]
        self.assertEqual(row.status, "incomplete")
        self.assertEqual(row.n, "")
        self.assertIsNone(analysis.ev.row(row))
        cells = panel.read(panel.P / "groups.csv")
        c = cells[
            (cells.trial == "NCT00701090")
            & (cells.term == "Hypoglycaemia")
            & (cells.severity == "other")
        ]
        self.assertEqual(c.at_risk.astype(int).sum(), 1037)

    def test_aggregate(self):
        t = records.frozen()
        with self.assertRaises(ValueError):
            analysis.estimate(t.head(2))
        x = t[(t.term == "Fall") & (t.severity == "serious")]
        with self.assertRaises(ValueError):
            analysis.estimate(pd.concat([x, x]))
        self.assertEqual(analysis.estimate(x).get("complete"), 5)

    def test_orientation(self):
        x = pd.DataFrame(
            [
                {
                    "drug": "a",
                    "against": "b",
                    "a": 1,
                    "b": 4,
                    "n": 20,
                    "m": 30,
                    "preferred": "b",
                }
            ]
        )
        y = analysis.reverse_if_needed(x)
        self.assertEqual(y[["a", "b", "n", "m"]].values.tolist(), [[4, 1, 30, 20]])
        self.assertEqual(x.drug.item(), "a")
        with self.assertRaises(ValueError):
            analysis.reverse_if_needed(x.assign(preferred="c"))

    def test_no_missing_answers(self):
        _, c = panel.frozen()
        self.assertEqual(len(c), 4 * 15)
        self.assertTrue(c[c.trial.eq("NCT01243424")].preferred.eq("linagliptin").all())
        self.assertEqual(
            len(c[(c.method == "balanced_generated") & c.preferred.isin(panel.SU)]), 2
        )

    def test_replicate(self):
        _v, w, _x, y, z = analysis.frozen()
        self.assertEqual(len(w), 6)
        self.assertFalse(w.supported.any())
        self.assertEqual(len(y), 45)
        self.assertEqual(len(z), 4 * 13 * 5)
        s = w[(w.term == "Hip fracture") & (w.population == "same two drugs")].iloc[0]
        self.assertEqual(s.complete, 0)
        self.assertTrue(np.isnan(s.estimate))
        self.assertEqual(s.holm, 1.0)
        self.assertFalse(z.trial.isin(["NCT01243424", "NCT01794143"]).any())

    def test_survey(self):
        t = survey.frozen()
        self.assertEqual(len(t), 10)
        self.assertTrue(t.loc[t.decision != "comparable", "difference"].isna().all())
        self.assertNotIn("sulfonylurea", survey.groups().group.tolist())
        row = {
            "age": 66,
            "fracture": 0,
            "drug": "glipizide",
            "uses_dpp_su": 1,
            "diabetes": 1,
            "year": 2019,
        }
        q = survey.select(
            pd.DataFrame([row, dict(row, year=2011), dict(row, fracture=1)])
        )
        self.assertEqual(q["first"].tolist(), [0])
        self.assertNotIn("uses_dpp_su", q)
        with self.assertRaises(ValueError):
            survey.select(q.assign(uses_dpp_su=1, uses_sulfonylurea=1))


if __name__ == "__main__":
    unittest.main()
