"""Test paired biopsy identity and reject a convenient but ambiguous order."""

import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports

with local_imports():
    import formation_pairs as p


class Paired(unittest.TestCase):
    def mock(self):
        names = [f"DB{i // 2:02d}" for i in range(12)]
        q = pd.DataFrame(
            {"id": list(range(12)), "participant": names, "post": [False, True] * 6}
        )
        x = pd.DataFrame(np.random.default_rng(9).normal(size=(10000, 12)))
        extra = x.copy()
        extra.columns = [f"{b}-D{n:02d}" for n, b in enumerate(names)]
        keys = pd.Series(["outside"] * len(x))
        return x, extra, keys, q

    def test_match_does_not_assume_time_order(self):
        x, extra, genes, q = self.mock()
        a = p.matching(x, extra[extra.columns[::-1]], genes, q)
        self.assertTrue(a.verified.all())
        self.assertEqual(list(extra), list(a.tmm))
        self.assertTrue((a.match > a.next_match).all())
        extra.iloc[:, 1] = extra.iloc[:, 0]
        self.assertFalse(p.matching(x, extra, genes, q).verified.any())

    def test_no_target_or_participant_mismatch(self):
        x, extra, genes, q = self.mock()
        bad = extra.copy()
        bad.columns = list(extra.columns[2:]) + list(extra.columns[:2])
        self.assertFalse(p.matching(x, bad, genes, q).verified.any())
        for marker in p.EXCLUDE:
            genes.iat[0] = marker
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                p.matching(x, extra, genes, q)

    def test_exact_null(self):
        a, _ = p.metrics(np.ones(6), 1)
        self.assertEqual((a["p"], a["correct"]), (2 / 64, 6))
        z, _ = p.metrics(np.zeros(6), -1)
        self.assertEqual((z["p"], z["correct"], z["ties"]), (1, 3, 6))

    def test_data_and_perturbations(self):
        p.run(None, None, True)
        q, x, t, d = [p.read(p.OUT / k) for k in p.FILES]
        self.assertTrue(q.verified.all() and q.id.is_unique and q.tmm.is_unique)
        self.assertTrue(q.groupby("participant").post.sum().eq(1).all())
        self.assertTrue(q.groupby("participant").size().eq(2).all())
        self.assertTrue((q.match > 0.9).all())
        for s, group in x.groupby("scale"):
            self.assertEqual(len(group), 6 * 14)
            for method, raw in group.groupby("method"):
                self.assertTrue(raw.participant.is_unique)
                np.testing.assert_array_equal(raw.after - raw.before, raw.change)
                tab, _ = p.metrics(
                    raw.change.to_numpy(), -1 if method == "breakdown" else 1
                )
                row = t[(t.scale == s) & (t.method == method)].iloc[0]
                for key, val in tab.items():
                    self.assertEqual(row[key], val)
        self.assertEqual(
            p.decision(t, d),
            {
                "formation": False,
                "breakdown": True,
                "advance": False,
                "model_credit": False,
            },
        )
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            p.decision(t.iloc[1:], d)


if __name__ == "__main__":
    unittest.main()
