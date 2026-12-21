"""Independent sign, fold, accuracy and attainable-error checks for the bone comparison."""

import json
import unittest

import numpy as np
import pandas as pd

import hip_evaluate as e
import hip_features as s
import hip_limit as limit
from hip_features import P, read


class TestHip(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = s.frozen()
        cls.m = (
            read(P / "development.csv.gz")
            .query("endpoint=='vertebral' and design=='primary'")
            .set_index("model", verify_integrity=True)
        )
        cls.f = read(P / "forecasts.csv.gz").query(
            "endpoint=='vertebral' and design=='primary'"
        )
        cls.external = read(P / "external.csv.gz").set_index(
            "trial", verify_integrity=True
        )

    def test_receipts_and_sizes(self):
        self.assertEqual(e.receipt(), json.loads((P / "evaluation.json").read_text()))
        self.assertEqual(self.values.shape, (12, 27))
        a = read(P / "diagnostics.csv")
        self.assertEqual(a.groupby(["tissue", "state"]).size().tolist(), [13] * 8)
        self.assertTrue(a.confirmed.all())
        self.assertEqual(len(self.f), 12)
        self.assertEqual(self.f.drug.nunique(), 9)
        self.assertEqual(set(self.f.train_drugs), {8})
        self.assertEqual(
            set(self.external[self.external.repeat].drug), {"zoledronic acid"}
        )

    def test_direction_and_reference(self):
        # Deliberately nonzero blank and response. The input has identical tissue directions.
        tissue = pd.DataFrame({k: [1.0, -1.0] for k in s.METHODS})
        v = np.full((13, 5, 2), 0.5)
        v[0, 0] = [0.6, 0.4]
        v[1:, 0] = [0.9, 0.1]
        v[:, 4] = v[:, 0]
        vals = {state: v.copy() for state in s.h.STATES}
        vals["reference"][1:, 0] = [0.95, 0.05]
        for tissue_name, expected in (("formation", 1), ("breakdown", -1)):
            result, _ = s.direction(tissue, vals, tissue_name)
            for name in s.METHODS:
                np.testing.assert_allclose(result[name, name, "balanced"], expected)
                np.testing.assert_allclose(result[name, name, "adjusted"], -expected)
        with self.assertRaises(ValueError):
            s.direction(tissue, {}, "formation")
        with self.assertRaises(ValueError):
            s.direction(tissue, vals, "unknown")

    def test_weights_on_tissues(self):
        for name in s.METHODS:
            np.testing.assert_allclose(
                self.values["joint_" + name],
                (self.values["formation_" + name] + self.values["breakdown_" + name])
                / 2,
                atol=1e-15,
                rtol=0,
            )
        self.assertLess(
            self.values.joint_generated.corr(
                self.values.formation_generated, method="spearman"
            ),
            0.26,
        )
        self.assertGreater(
            self.values.joint_generated.corr(
                self.values.breakdown_generated, method="spearman"
            ),
            0.97,
        )

    def test_fold_independence(self):
        for drug, q in self.f.groupby("drug"):
            train = self.f[self.f.drug != drug]
            trained, p = e.coefficients(train, q, self.values)
            # The held outcomes and test distribution cannot enter preprocessing.
            z = self.values.copy()
            z.loc[drug, s.MAIN] += 100
            changed, _ = e.coefficients(train, q.assign(ratio=np.nan), z)
            self.assertEqual(trained, changed)
            np.testing.assert_allclose(np.exp(p), q[e.MAIN], atol=1e-11, rtol=0)
            # Explicitly repeating every study for one training drug leaves its weight fixed.
            augmented = pd.concat(
                [train, train[train.drug.eq(train.drug.iloc[0])]], ignore_index=True
            )
            _, r = e.coefficients(augmented, q, self.values)
            np.testing.assert_allclose(r, p, atol=1e-11, rtol=0)

    def test_recalculate_error(self):
        models = [limit.BASE, e.MAIN]
        u = (
            abs(np.log(self.f[models].div(self.f.ratio, axis=0)))
            .groupby(self.f.drug)
            .mean()
        )
        np.testing.assert_allclose(u.mean(), self.m.loc[models].mae, atol=1e-12)
        self.assertEqual((u[e.MAIN] > u[limit.BASE]).sum(), 8)
        self.assertAlmostEqual(u[e.MAIN].mean() / u[limit.BASE].mean(), 1.1, places=4)
        self.assertEqual(self.m.mae.idxmin(), limit.BASE)
        self.assertEqual(self.m.at[e.MAIN, "worst_trial"], "MEN")

    def test_missing_odds_remain_missing(self):
        self.assertEqual(
            self.external.index[self.external.odds_ratio.eq("")].tolist(),
            ["Reginster-2001"],
        )
        scored = read(P / "followup.csv.gz").query("model=='hip_joint_generated'")
        self.assertEqual(
            set(scored[~scored.repeat].trial), {"Watts-1990", "McCloskey-2004"}
        )
        self.assertEqual(len(scored), 3)
        self.assertNotIn("Reginster-2001", scored.trial.tolist())

    def test_unrestricted_limit(self):
        b = limit.audit().set_index("model", verify_integrity=True)
        self.assertAlmostEqual(b.at[e.MAIN, "upper"], 0.02288742353471518)
        self.assertEqual(b.at["hip_change", "upper"], 0)
        # Sweep the missing ratio over an extreme range. Include both exact optima.
        f = self.external[~self.external.repeat].copy()
        missing = f.index == "Reginster-2001"
        for name, row in b.iterrows():
            sums = {
                k: np.abs(
                    np.log(
                        f.loc[~missing, k] / f.loc[~missing, "odds_ratio"].astype(float)
                    )
                ).sum()
                for k in (limit.BASE, name)
            }
            a, beta = np.log([f.at["Reginster-2001", k] for k in [limit.BASE, name]])
            x = np.r_[np.linspace(-20, 20, 5001), a, beta]
            l = sums[limit.BASE] + abs(x - a)
            r = sums[name] + abs(x - beta)
            u = 1 - r / l
            self.assertAlmostEqual(row.upper, max(0, u.max()))
            self.assertAlmostEqual(row.lower, min(0, u.min()))
            self.assertAlmostEqual(row.min_difference, min((r - l) / 3))
            self.assertAlmostEqual(row.max_difference, max((r - l) / 3))

    def test_unusable_bound(self):
        for err in (0, -1, np.nan, np.inf):
            with self.assertRaises(ValueError):
                limit.bounds(1, err, 1, 1)
            with self.assertRaises(ValueError):
                limit.bounds(1, 1, err, 1)


if __name__ == "__main__":
    unittest.main()
