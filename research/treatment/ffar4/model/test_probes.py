"""Synthetic checks for fixed dose and whole-profile tests, with no model downloads."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from decisions import (
    aggregate,
    bone_ranking,
    decisions,
    normalize,
    projections,
    recovery,
    score,
)
from probes import IDENTITIES, SEED


def toy(task):
    names = [n + "@" + u for n, _, _, _, levels in IDENTITIES[task] for u in levels]
    n = 2 if task == "osteoclast" else 4
    data = {
        f"p{i}": {k: pd.DataFrame(np.eye(8), columns=names) for k in SEED}
        for i in range(n)
    }
    v = pd.Series([1, 2, 3, 2, 1, 6, 7, 8] if n == 2 else [1, 2, 3, 1, 2, 3, 2, 1])
    return data, {p: {"direct": v, "v17": v} for p in data}


class Panels(unittest.TestCase):
    def test_normalization(self):
        d = np.array([[0.0, 3.0, 1.0], [0.0, 4.0, 0.0]])
        np.testing.assert_allclose(normalize(d), [[0.0, 0.6, 1.0], [0.0, 0.8, 0.0]])
        x = pd.DataFrame(d, index=["A", "B"])
        refs = pd.DataFrame([[1, 0], [0, 1], [9, 9]], index=["B", "A", "D"])
        a, n = score(x, refs)
        self.assertEqual(n, 2)
        np.testing.assert_allclose(a, [0.0, 0.7, 0.5])

    def test_both(self):
        for task in IDENTITIES:
            x, r = toy(task)
            recover = recovery(task, x)
            assert recover.correct.all()
            pred = aggregate(projections(x, r))
            checks, levels, verdict = decisions(task, pred, recover)
            self.assertTrue(checks.qualifies.all())
            self.assertTrue(levels.total.eq(3 * len(x)).all())
            self.assertTrue(verdict.supports_dose_comparison.item())
            if task == "osteoclast":
                with tempfile.TemporaryDirectory() as d:
                    for mode in [True, False]:
                        bone_ranking(Path(d), pred, mode)
                    a = pd.read_csv(Path(d) / "forecast.csv")
                    self.assertEqual(
                        a[
                            (a.rule == "direct") & (a.check == "full") & a.pick
                        ].name.item(),
                        "zaprinast",
                    )
                    self.assertFalse(a[a.rule == "constant"].pick.any())

    def test_ties_fail(self):
        x, r = toy("basal")
        x["p1"][SEED[-1]].iloc[:, :] = 0
        rep = recovery("basal", x)
        self.assertFalse(rep.correct.all())
        self.assertTrue((rep.matched == "tie").any())
        a = aggregate(projections(x, r))
        _, _, gate = decisions("basal", a, rep)
        self.assertFalse(gate.supports_dose_comparison.item())

    def test_wrong_profile(self):
        x, r = toy("osteoclast")
        r["p1"]["v17"] = -r["p1"]["v17"]
        a = aggregate(projections(x, r))
        checks, _, gate = decisions("osteoclast", a, recovery("osteoclast", x))
        self.assertFalse(gate.all_direction_checks.item())
        self.assertTrue(checks[checks.rule == "direct"].qualifies.all())
        self.assertEqual(len(checks), 12)


if __name__ == "__main__":
    unittest.main()
