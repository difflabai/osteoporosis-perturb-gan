"""Check donor exclusion, projection, error accounting and the exact null size."""

import unittest

import numpy as np
import pandas as pd

import erosion as e


class ErosionCheck(unittest.TestCase):
    def test_mask(self):
        x = np.arange(40).reshape(8, 5)
        keep = np.array([1, 0, 1, 1, 0], dtype=bool)
        other = x.copy()
        other[:, ~keep] = -100
        self.assertTrue(
            np.array_equal(
                e.project(x, np.ones(5), keep), e.project(other, np.ones(5), keep)
            )
        )
        np.testing.assert_array_equal(
            e.project(x, np.arange(5), keep), 2 * x[:, 2] + 3 * x[:, 3]
        )

    def test_no_in_sample_labels(self):
        z = {key: {"a": np.arange(8) ** 2} for key, _, _ in e.groups()}
        y = np.arange(8) + 1
        for omit in (None, *range(8)):
            m = e.linear_map(z, "a", omit)
            for _, _, test in e.groups():
                other = y.copy()
                other[test] = -999
                np.testing.assert_allclose((m @ other)[test], (m @ y)[test])
                if omit is not None:
                    self.assertFalse(m[:, omit].any() or m[omit].any())

    def test_no_training_leak_during_scaling(self):
        x = np.arange(8, dtype=float)
        tr = np.array([2, 3, 4, 5])
        te = np.array([0, 1, 6, 7])
        old = e.ridge(x, tr, te)
        x[7] = 90.0
        np.testing.assert_allclose(e.ridge(x, tr, te)[:3], old[:3])

    def test_saved_errors(self):
        rows = pd.read_csv(e.HERE / "erosion.csv").set_index("method")
        self.assertEqual(len(rows), 21)
        np.testing.assert_allclose(
            1 - rows.mse / rows.at["mean", "mse"], rows.gain, atol=1e-10
        )
        p = rows.drop("mean").p_gain
        np.testing.assert_allclose(p * 40320, np.round(p * 40320), atol=1e-6)
        self.assertTrue((rows.drop("mean").holm >= p).all())
        self.assertTrue((rows.gain <= 0).all())

    def test_external_labels_and_maturation(self):
        t = pd.read_csv(e.HERE / "external.csv")
        self.assertFalse(t.duplicated(["model", "gene"]).any())
        self.assertEqual(set(t.gene), set(e.FIVE))
        self.assertTrue((t.early_n == 8).all() and (t.late_n == 8).all())
        r = pd.read_csv(e.HERE / "internal.csv")
        self.assertTrue((r.groupby("model").size() == 15).all())
        self.assertEqual(
            r.query("model=='separate_3000' and gene=='SPP1'").same_sign.sum(), 3
        )

    def test_learning_curve_coverage(self):
        x = pd.read_csv(e.HERE / "learning.csv").set_index(["method", "labels"])
        self.assertEqual(x.loc[(e.PRIMARY, 6), "held"], 2)
        self.assertEqual(x.loc[(e.PRIMARY, 5), "held"], 8)
        self.assertGreater(x.loc[(e.PRIMARY, 2), "max_abs_weight"], 1)


if __name__ == "__main__":
    unittest.main()
