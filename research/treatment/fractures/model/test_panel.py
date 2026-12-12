import unittest

import numpy as np
import pandas as pd

from score_panel import HERE, PROFILES, SEED, contrasts, project, seal


def synthetic():
    frame = pd.DataFrame(np.eye(4), index=list("WXYZ"), columns=list("abcd"))
    samples = {p: {s: frame.copy() for s in SEED} for p in PROFILES}
    refs = {p: {"whole_v17": frame.a, "whole_direct": frame.b} for p in PROFILES}
    return samples, refs


class Panel(unittest.TestCase):
    def test_seal(self):
        panel = seal()
        self.assertEqual(len({x["name"] for x in panel}), 12)
        schedule = pd.read_csv(HERE / "prompts.csv")
        self.assertEqual(schedule.sha256.nunique(), 6)
        self.assertEqual(schedule.rows.sum(), 84)

    def test_matched_blanks(self):
        v = {
            k: np.array([x, x + 2.0])
            for k, x in [("blank1", 2), ("blank2", 4), ("sample@0.1", 5)]
        }
        frame, gap = contrasts(v, list("ab"))
        self.assertAlmostEqual(gap, np.sqrt(8))
        np.testing.assert_allclose(frame["sample"], [2, 2])
        v["sample@1"] = np.ones(2)
        with self.assertRaises(ValueError):
            contrasts(v, list("ab"))

    def test_recovery_and_sign(self):
        samples, refs = synthetic()
        raw, out, hits = project(samples, refs)
        self.assertTrue(hits.exact.eq(1).all())
        mask = (out.name == "a") & (out.rule == "v17")
        self.assertEqual(mask.sum(), 6)
        self.assertTrue(out[mask].score.eq(1).all())
        self.assertTrue(raw.genes.eq(4).all())

    def test_tie_is_not_a_hit(self):
        samples, refs = synthetic()
        for by in samples.values():
            for frame in by.values():
                frame[:] = 1.0
        _, _, hits = project(samples, refs)
        self.assertFalse(hits.exact.any())

    def test_omitted_seeds_and_profiles(self):
        samples, refs = synthetic()
        samples["day9"][61] *= -5
        _, out, _ = project(samples, refs)
        rows = out[(out.name == "a") & (out.rule == "v17")].set_index("check")
        self.assertAlmostEqual(rows.loc["omit_61", "score"], 1)
        self.assertAlmostEqual(rows.loc["omit_day9", "score"], 1)
        self.assertAlmostEqual(rows.loc["omit_oc_like", "score"], -1)
        self.assertAlmostEqual(rows.loc["full", "score"], 0)


if __name__ == "__main__":
    unittest.main()
