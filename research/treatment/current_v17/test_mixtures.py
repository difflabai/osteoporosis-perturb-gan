"""Toy controls and archive checks for the fixed-size proposal search."""

import unittest

import numpy as np

import mixture_rules as v


class MixtureTests(unittest.TestCase):
    def setUp(self):
        self.keys = v.m.FEATURES
        self.groups = [self.keys] * 8

    def test_starts_masks_and_projection(self):
        a, keep = v.starts(self.keys, self.groups, [])
        np.testing.assert_array_equal(a[:16], np.eye(16))
        np.testing.assert_allclose(v.project(a, keep), a, atol=1e-15)
        b, mask = v.starts(self.keys, self.groups, [self.keys[0], self.keys[-1]])
        self.assertEqual(b.shape, (64, 16))
        for bank in [
            b,
            v.project(np.linspace(-10, 6, 32).reshape(2, 16), mask),
            v.fresh(np.random.default_rng(4), 50, mask),
        ]:
            self.assertTrue((bank[:, ~mask] == 0).all())
            self.assertTrue((bank >= 0).all())
            np.testing.assert_allclose(bank.sum(1), 1)
        with self.assertRaises(ValueError):
            v.starts(self.keys, self.groups, ["invalid"])
        with self.assertRaises(ValueError):
            v.project(np.full_like(a, np.nan), keep)

    def test_deterministic_ties_and_held_order(self):
        rng = np.random.default_rng(302)
        a, keep = v.starts(self.keys, self.groups, [])
        x = rng.normal(size=(72, 16))
        z = rng.normal(size=(30, 16))
        # One input has the exact order. A tie cannot replace the winner.
        task = np.where(x[:, 0, None] > x[:, 0])

        def toy(examples, seed, arm):
            self.assertEqual(arm, "v21-linear")
            self.assertEqual((24, 16), examples.shape)
            return {
                "status": "completed",
                "steps": [{"step": 1200, "raw": examples.tolist()}],
            }

        w, _, r = v.proposals(x, task, z, a, keep, toy)
        np.testing.assert_array_equal(w[v.PG], a[0])
        self.assertFalse(r.accepted.any())
        w2, _, _ = v.proposals(x, task, -z, a, keep, toy)
        np.testing.assert_array_equal(w2[v.PG], w[v.PG])
        # Every unrelated ordering is equally likely under independent labels.
        score = v.utilities(
            a[:1], x, (np.r_[task[0], task[1]], np.r_[task[1], task[0]])
        )
        self.assertAlmostEqual(float(score[0]), 0.5)


class WithinTests(unittest.TestCase):
    def test_train_never_receives_held_labels(self):
        import within_fit as f

        rng = np.random.default_rng(55)
        n = 64
        family = np.arange(n) // 2
        folds = family % 4
        static = rng.normal(size=(n, 16))
        kernel = static @ static.T / 16
        model = f.m.Study(
            family,
            folds,
            family,
            static,
            {k: kernel for k in [1, 4, 5, 9, 11, 13, 15]},
            np.ones((n, 4)),
        )
        model.validate()
        y = (np.arange(n) % 3 == 0).astype(float)
        train, test = model.split(0, 1)
        u, z, p = f.fit_rows(model, train, y[train], test)
        y[test] = 1 - y[test]
        a, b, q = f.fit_rows(model, train, y[train], test)
        for x, r in [(u, a), (z, b), (p[0], q[0]), (p[1], q[1])]:
            np.testing.assert_array_equal(x, r)
        self.assertTrue((folds[train][p[0]] == folds[train][p[1]]).all())
        self.assertTrue((family[train][p[0]] != family[train][p[1]]).all())
        with self.assertRaises(ValueError):
            f.fit_rows(model, train, y[train], train)

    def test_real_holdout(self):
        import within_fit as w

        panel, z, q = w.frozen()
        self.assertEqual(panel.key.nunique(), 1139)
        self.assertEqual(panel.family.nunique(), 608)
        self.assertTrue(panel.groupby("family").fold.nunique().eq(1).all())
        self.assertTrue(q.groupby(["fraction", "rule", "fold"]).size().eq(5).all())
        self.assertTrue(z.groupby("fraction").key.nunique().eq(1139).all())
        labels = w.s.table(w.b.ROOT / "outcomes.csv")
        self.assertEqual(labels.warn.sum(), 48)
        self.assertEqual(labels[labels.warn].family.nunique(), 25)
        weights = w.s.table(w.ROOT / "weights.csv.gz")
        for arm in [w.FULL, w.NOCELL, w.NOGEN]:
            wts = weights[weights.arm.eq(arm)]
            np.testing.assert_allclose(wts[w.m.FEATURES].sum(1), 1)
            self.assertTrue((wts[w.ARMS[arm]] == 0).all().all())
        summary = w.s.table(w.ROOT / "summary.csv")
        top = summary[summary.fraction == 1].set_index("rule")
        self.assertEqual(
            top.loc[[w.MAIN, w.m.MEASURED, w.m.FITTED], "found"].tolist(), [7, 8, 11]
        )

    def test_other_labs(self):
        import osteoblast_eval as e

        t = e.s.table(e.ROOT / "outcomes.csv")
        self.assertEqual(t.key.nunique(), 1139)
        self.assertEqual(t.warn.sum(), 48)
        self.assertTrue((t.maximum.gt(30) == t.warn).all())
        shared = e.s.table(e.tt.ROOT / "outcomes.csv")
        self.assertEqual(shared.key.nunique(), 587)
        self.assertEqual(shared[shared.warn].family.nunique(), 7)
        self.assertFalse(set(shared.key) - set(t.key))
        self.assertEqual(int((shared.atp_warn & shared.warn).sum()), 12)
        self.assertEqual(int((shared.air_warn & shared.warn).sum()), 2)


if __name__ == "__main__":
    unittest.main()
