"""Controls for the matched-panel bone study and diagnostic checks."""

import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_bridge as b
    import formation_bridge_checks as a
    import formation_bridge_eval as score
    import formation_bridge_precision as sensitivity
    import formation_bridge_rank as br
require_local(b, br, score, a, sensitivity)


class BoneStudy(unittest.TestCase):
    def test_complete_inputs(self):
        t, v = b.frozen()
        self.assertEqual(len(t), 1216)
        self.assertEqual(t.prompt_hash.nunique(), 1216)
        self.assertEqual(b.audit(t, v)["prefix_exact"], 152)
        broken = t.copy()
        broken.loc[0, "key"] = broken.loc[1, "key"]
        with self.assertRaises(ValueError):
            b.audit(broken, v)

    def test_training_cannot_use_reserved_outcomes(self):
        v, k, order = br.r.inputs.study()
        y = br.r.fit.training(v)
        y[np.flatnonzero(v.test)[0]] = 0
        with self.assertRaisesRegex(ValueError, "Test data"):
            br.fit(v, k, y, order, {}, False)

    def test_intervals_for_shared_unknowns(self):
        z = pd.DataFrame(
            {
                "key": list("abcdef"),
                "rank": range(1, 7),
                "rule": "x",
                "slot": [np.nan, 0, 0, 1, 1, np.nan],
                "score": range(6),
            }
        )
        q = z.assign(rule="y", rank=[1, 2, 3, 4, 6, 5])
        row = score.compare(pd.concat([z, q]), "x").set_index("reference").loc["y"]
        self.assertEqual(
            (row.shared, row.extra, row.min_extra, row.max_extra), (4, 1, 0, 1)
        )
        with self.assertRaises(ValueError):
            score.compare(pd.concat([z, q.iloc[:-1]]), "x")

    def test_shared_directions(self):
        t = br.frozen()
        mask = t.pool.eq("near") & t.fraction.eq(1)
        near = t[mask].pivot(index="key", columns="rule", values="score")
        self.assertEqual(len(near), 37)
        for method in br.r.PAIRS:
            for tissue in br.NAMES:
                pair = (tissue, method)
                axis = near[br.RNA[pair]].rank(pct=True)
                forward = near[br.GEM[pair]].rank(pct=True)
                np.testing.assert_allclose(
                    (axis + forward) / 2, near[br.BOTH[pair]], rtol=0, atol=1e-12
                )
        self.assertEqual(len(a.panel()), 79)

    def test_dose_and_rounding(self):
        v = pd.DataFrame(
            {
                "cell_iname": list("aaabbbb"),
                "pert_dose": [3.33, 3.33333, 10.0, 0.5, 1.49, 1.5, 6.0],
                "sig_id": list("abcdefg"),
            }
        )
        self.assertEqual(a.matches(v, 3).sig_id.tolist(), ["a", "f"])
        self.assertEqual(a.matches(v, 3.5).sig_id.tolist(), ["b", "g"])
        self.assertEqual(sensitivity.rounded(v, 3).sig_id.tolist(), ["a", "b", "f"])
        self.assertEqual(sensitivity.rounded(v, 3.5).sig_id.tolist(), ["a", "b", "g"])
        self.assertTrue(a.matches(v, 0.01).empty)
        with self.assertRaises(ValueError):
            sensitivity.rounded(pd.concat([v, v]), 3)

    def test_line_weights_and_omissions(self):
        z = pd.DataFrame({"pos": [0, 1, 2], "cell_iname": ["a", "a", "b"]})
        q = a.line_means(z, np.array([[1, 0], [10, 0], [0, 2]]), [0, 1])
        samples = list(a.line_checks(q))
        np.testing.assert_allclose(samples[0][2], [0.5, 0.5])
        self.assertEqual(len(samples), 5)
        np.testing.assert_allclose(samples[2][2], [0, 1])
        self.assertEqual(len(list(a.line_checks(q.iloc[:1]))), 2)

    def test_rank_ties_and_centering(self):
        ix = pd.Index(["z", "a", "b"])
        np.testing.assert_array_equal(a.ranks(np.array([1, 1, 0]), ix), [2, 1, 3])
        x = np.array([[1, 4, -1], [3, 0, 9]])
        np.testing.assert_allclose(br.r.unit(x + 3), br.r.unit(x))
        with self.assertRaises(ValueError):
            a.ranks([0, np.nan, 1], ix)


if __name__ == "__main__":
    unittest.main()
