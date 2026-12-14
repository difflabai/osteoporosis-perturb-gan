"""Invariants independent of the original XPT downloads."""

import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from analysis import decide, design, fit_linear, linearization, predict

HERE = Path(__file__).resolve().parent


class Survey(unittest.TestCase):
    def test_weighted_fit(self):
        x = np.column_stack([np.ones(5), np.arange(5)])
        y = np.array([1.0, 3.0, 4.0, 6.0, 13.0])
        w = np.arange(1, 6)
        ids = np.repeat(np.arange(len(y)), w)
        beta = np.linalg.lstsq(x[ids], y[ids], rcond=None)[0]
        np.testing.assert_allclose(fit_linear(x, y, w), beta, atol=1.0e-12)
        np.testing.assert_allclose(
            fit_linear(x, np.c_[y, -y], 10 * w), np.c_[beta, -beta]
        )

    def test_zero_contribution_in_domain(self):
        pc = pd.DataFrame(
            {"wave": list("DDDDE"), "stratum": [1, 1, 2, 2, 3], "psu": list("abcde")}
        )
        d = pc.iloc[[0, 0, 1, 3]].reset_index(drop=True)
        se, df = linearization(d, pc, np.array([1, 2, -1, -2]))
        # a=3 versus b=-1, c=0 versus d=-2. No E wave in this domain.
        self.assertEqual(df, 2)
        self.assertAlmostEqual(se, np.hypot(4, 2))

    def test_train_only(self):
        z = pd.DataFrame(
            {
                "first": [1, np.nan, 3, 5000, np.nan],
                "constant": [0, 0, 0, 2, 1],
                "unknown": [np.nan] * 3 + [1, 2],
                "complete": [2, 3, 6, np.nan, 7],
            }
        )
        x, cols = design(z, 3)
        self.assertEqual(cols, ["intercept", "first", "complete", "missing_first"])
        np.testing.assert_equal(x[:, 1], [1, 2, 3, 5000, 2])
        self.assertEqual(x[3, 2], 3)
        np.testing.assert_equal(x[:, 3], [0, 1, 0, 0, 1])

    def test_prediction_uses_no_test_outcome(self):
        n = 64
        rng = np.random.default_rng(481)
        a = pd.DataFrame(
            rng.normal(size=(n, 13)),
            columns=[
                "RIDAGEYR",
                "BMXHT",
                "BMXBMI",
                "INDFMPIR",
                "education",
                "diabetes",
                "LBXSCR",
                "urine",
                "genistein",
                "daidzein",
                "fev",
                "ratio",
                "RIDRETH1",
            ],
        )
        a = a.assign(w=1.0, smoke="former", RIAGENDR=1)
        tr, te = a.iloc[:60], a.iloc[60:]
        out = predict(tr, te.drop(columns=["fev", "ratio"]), "lung")
        again = predict(tr, te.assign(fev=9e6, ratio=-1), "lung")
        self.assertEqual(len(out), 7)
        for k in out:
            np.testing.assert_equal(out[k], again[k])

    def test_scored_waves_and_decision(self):
        a = pd.read_csv(HERE / "associations.csv")
        p = pd.read_csv(HERE / "prediction.csv")
        for endpoint, waves, n in [("neck", "DEF", 748), ("fev", "EF", 759)]:
            m = p.query(
                "outcome==@endpoint and spec=='both' and fraction==1 and model=='linear'"
            ).set_index("wave")
            held = m.drop(index="pooled")
            self.assertEqual(set(held.index), set(waves))
            self.assertTrue(((held.training_n + held.test_n) == n).all())
            self.assertEqual(held.test_n.sum(), n)
        pd.testing.assert_frame_equal(decide(a, p), pd.read_csv(HERE / "decision.csv"))
        a.loc[:, "coefficient"] = 1.0
        a.loc[:, "p"] = 0.001
        p.loc[:, "gain_pct"] = 1.01
        self.assertTrue(decide(a, p).qualifies.all())
        p.loc[
            (p.wave == "E") & (p.outcome == "fev") & (p.model == "trees"), "gain_pct"
        ] = 0
        self.assertEqual(decide(a, p).qualifies.tolist(), [True, False])


if __name__ == "__main__":
    unittest.main()
