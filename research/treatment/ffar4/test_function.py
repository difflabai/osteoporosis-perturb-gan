import unittest

import numpy as np
from sklearn.linear_model import Ridge

from estimate import gradient, holm, supervised
from freeze import ALL, coefficient, groups, linear_map, standard
from measured import paired


class Functional(unittest.TestCase):
    def setUp(self):
        r = np.random.default_rng(221)
        self.x = r.normal(size=(8, 11))
        self.y = r.uniform(1, 11, 8)
        self.z = {n: {m: self.x for m in (*ALL, "TRAP")} for n, _, _ in groups()}

    def test_unit_penalty(self):
        x = self.x
        direct = linear_map(self.z, "genes") @ self.y
        for _, tr, te in groups():
            a = x[tr] - x[tr].mean(0)
            s = np.mean(np.sum(a * a, axis=1))
            model = Ridge(alpha=s, fit_intercept=True).fit(x[tr], self.y[tr])
            np.testing.assert_allclose(model.predict(x[te]), direct[te], atol=1e-10)
            np.testing.assert_allclose(
                model.coef_, gradient(x[tr], self.y[tr]), atol=1e-10
            )

    def test_no_own_influence(self):
        for _, tr, te in groups():
            a = linear_map(self.z, "v17")
            changed = self.y.copy()
            changed[te] += 999
            np.testing.assert_allclose((a @ changed)[te], (a @ self.y)[te])
            self.assertEqual(a[np.ix_(te, te)].sum(), 0.0)
            np.testing.assert_allclose(
                standard(self.y, tr)[tr], standard(changed, tr)[tr]
            )
        for i in range(8):
            a = linear_map(self.z, "genes", i)
            self.assertEqual(np.count_nonzero(a[i, :]) + np.count_nonzero(a[:, i]), 0)

    def test_constant(self):
        z = np.ones((8, 1))
        for _, tr, te in groups():
            np.testing.assert_allclose(
                coefficient(z, tr, te) @ self.y[tr], self.y[tr].mean()
            )
            self.assertFalse(standard(z, tr).any())

    def test_permutation(self):
        perm = np.stack([self.y, self.y[::-1], self.y])
        frame = supervised(self.z, self.y, perm)
        self.assertTrue(frame.p_gain.iloc[1:].ge(2 / 3).all())
        self.assertTrue(frame.holm.iloc[1:].eq(1.0).all())
        np.testing.assert_allclose(
            holm([0.03125, 0.0625, 0.03125, 0.65625]), [0.125, 0.125, 0.125, 0.65625]
        )

    def test_paired_ignores_missing(self):
        m = paired([10, 20, np.nan, 4, 5], [5, 10, 10, 2, 2.5], "synthetic", "erosion")
        self.assertEqual(m["pairs"], 4)
        self.assertEqual(m["mean_fraction"], 0.5)
        self.assertEqual(m["p"], 0.125)
        self.assertEqual(m["lower_second"], 4)
        self.assertEqual(m["fraction_at_least_30"], 4)


if __name__ == "__main__":
    unittest.main()
