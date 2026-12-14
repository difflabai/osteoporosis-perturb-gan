"""Data-free checks on drug grouping, score direction, controls and resampling."""

import unittest

import numpy as np
import pandas as pd

from forecast import chemistry, external, indices, metrics, predict, validate, weights
from stability import enumerate_samples, ordering, refit
from trials import HERE


def fixture():
    x = pd.DataFrame(
        {
            "trial": list("abcdefg"),
            "drug": list("AABCDEF"),
            "group": list("xxxyyzz"),
            "bmd": [2, 3, 4, 5, 6, 7, 8],
        }
    )
    return x.assign(ratio=np.exp(-0.2 * x.bmd + 0.1))


class Check(unittest.TestCase):
    def test_drug_weights(self):
        t = fixture()
        np.testing.assert_allclose(weights(t), [0.5, 0.5, 1, 1, 1, 1, 1])

    def test_disjoint(self):
        t = fixture()
        for mode in ["primary", "class_out", "curve_0.5", "curve_0.75"]:
            seen = []
            for u, v in indices(t, mode):
                self.assertFalse(set(u.drug) & set(v.drug))
                if mode == "class_out":
                    self.assertFalse(set(u.group) & set(v.group))
                seen += v.trial.tolist()
            self.assertEqual(sorted(seen), sorted(t.trial))
        with self.assertRaises(ValueError):
            predict(t, t.iloc[:1])

    def test_train_only(self):
        x = fixture()
        w = validate(x, "primary")
        np.testing.assert_allclose(w.hip_change, np.log(x.ratio))
        a = x.copy()
        a.loc[:1, "ratio"] *= 4
        z = validate(a, "primary")
        np.testing.assert_allclose(z.iloc[:2], w.iloc[:2])
        self.assertGreater(
            float(abs(z.hip_change.iloc[-1] - w.hip_change.iloc[-1])), 0.01
        )

    def test_auxiliary_terms_and_no_contamination(self):
        t = fixture()
        k = pd.DataFrame(np.eye(6), index=list("ABCDEF"), columns=list("ABCDEF"))
        features = pd.DataFrame(
            {
                "v17": np.arange(6),
                "separate": np.arange(6) + 3,
                "empirical": np.arange(6) * 0.01,
                "direct": -np.arange(6),
            },
            index=list("ABCDEF"),
        )
        out = validate(t, "primary", k, features)
        np.testing.assert_allclose(out.hip_v17, np.log(t.ratio))
        np.testing.assert_allclose(out.direct, out.v17)
        np.testing.assert_allclose(out.hip_chemistry, np.log(t.ratio))
        features.loc["F", "v17"] += 1000
        rerun = validate(t, "primary", k, features)
        self.assertAlmostEqual(rerun.hip_v17.iloc[-1], out.hip_v17.iloc[-1], places=7)
        self.assertTrue(np.isfinite(rerun.to_numpy()).all())

    def test_same_molecule_at_external_visit(self):
        t = fixture()
        inp = t.iloc[:1].assign(sample="other", comparison="PBO")
        a = external(t, inp)
        alt = t.copy()
        alt.loc[:1, "ratio"] = 50
        b = external(alt, inp)
        pd.testing.assert_frame_equal(a, b)
        self.assertEqual(a.train_drugs.iloc[0], 5)
        self.assertTrue(a.extrapolated.iloc[0])

    def test_ordering(self):
        t = fixture()
        stats = ordering(t).set_index("model")
        self.assertEqual(stats.loc["training_mean", "pair_concordance"], 0.5)
        self.assertEqual(stats.loc["hip_change", "pair_concordance"], 1.0)
        self.assertEqual(stats.loc["hip_change", "drug_pairs"], 15)

    def test_boot_matches_leave_drug_out(self):
        t = fixture()
        t.loc[1, "ratio"] = 0.17
        w = validate(t, "primary")
        m = metrics(t, w).set_index("model")
        b = refit(t, np.ones((1, 6)))[0]
        np.testing.assert_allclose(b, m.loc[["training_mean", "hip_change"], "mae"])
        counts = np.array([[1, 1, 0, 2, 0, 2]])
        a = refit(t, counts)
        t.loc[t.drug.isin(["C", "E"]), "ratio"] = 0.99
        np.testing.assert_allclose(a, refit(t, counts))

    def test_exact_counts(self):
        c, m = enumerate_samples(4)
        self.assertEqual(len(c), 13)
        self.assertAlmostEqual(float(m.sum()), (144 + 24) / 4**4)
        self.assertTrue(np.all(c.sum(axis=1) == 4))

    def test_panel(self):
        k = chemistry()
        self.assertEqual(len(k), 12)
        np.testing.assert_allclose(k, k.T)
        np.testing.assert_allclose(np.diag(k), 1)

    def test_coverage(self):
        checks = pd.read_csv(HERE / "markers.csv")
        self.assertEqual(len(checks), 59)
        self.assertEqual(int(checks.table_available.sum()), 28)
        self.assertLess(abs(checks.difference).max(), 0.011)
        x = pd.read_csv(HERE / "validation_inputs.csv")
        self.assertFalse("ratio" in x)
        self.assertEqual(len(x), 13)


if __name__ == "__main__":
    unittest.main()
