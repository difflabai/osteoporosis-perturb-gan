"""Readout, identity, direction, family exclusion and end-to-end checks."""

import json
import unittest

import numpy as np
import pandas as pd
from rdkit import Chem

import confirm
import outcome_check as check
import paper
import predictors as fit
import rna
from library import HERE, read


class LibraryTests(unittest.TestCase):
    def test_slots(self):
        slots = read("library.csv")
        self.assertEqual(len(slots), 1280)
        self.assertTrue(slots.location.is_unique)
        self.assertEqual(
            slots.location.str.split("-").str[0].value_counts().tolist(), [80] * 16
        )
        calls = read("reported.csv")
        self.assertEqual(len(paper.verify(calls)), 11)
        x = calls.copy()
        x.loc[0, "location"], x.loc[1, "location"] = tuple(x.loc[[1, 0], "location"])
        with self.assertRaises(ValueError):
            paper.verify(x)
        x = calls.copy()
        x.loc[0, "category"] = "other"
        with self.assertRaises(ValueError):
            paper.verify(x)

    def test_parent(self):
        for sm in ["CC(=O)[O-].[Na+]", "CCCC.CCCC", "CCCCN.CCCCN"]:
            code = Chem.MolToInchiKey(Chem.MolFromSmiles(sm))
            self.assertEqual(bool(confirm.parent(sm, code)[0]), "Na" in sm)
            self.assertFalse(confirm.parent(sm, "bad")[0])
        self.assertFalse(confirm.stereo("(±)-compound", "C[C@H](N)CO"))
        self.assertFalse(confirm.stereo("cis-compound", "C/C=C/C"))
        self.assertFalse(confirm.stereo("L-compound", "CC(N)CO"))

    def test_identity(self):
        x = read("compounds.csv")
        self.assertTrue(x.key.is_unique)
        self.assertEqual(len(x), 1057)
        self.assertEqual(x.primary.sum(), 974)
        self.assertEqual(x.first_pass.sum(), 719)
        self.assertTrue(x[x.verified & ~x.two_sources].empty)
        self.assertTrue(x[x.verified & (~x.primary | ~x.listed | x.hold)].empty)
        self.assertEqual(int(x.verified.sum()), 76)
        self.assertTrue(x.um.eq(10).all())

    def test_directions(self):
        t, _ = rna.axes()
        c = read("components.csv").set_index(["key", "pool"])
        m = read("amounts.csv").set_index(["key", "pool"])
        t = t.set_index(["key", "pool"])
        np.testing.assert_allclose(t[rna.PANEL], -m.loc[t.index].breakdown_best)
        np.testing.assert_allclose(t[rna.DIRECT], -m.loc[t.index].formation_measured)
        for g in rna.GENES:
            np.testing.assert_allclose(
                t["Without " + g], c.loc[t.index].drop(columns=g).mean(axis=1)
            )
        for pool, lo, hi in [("near", 5, 20), ("exact", 10, 10)]:
            y = m.xs(pool, level="pool")
            self.assertTrue((y.lowest >= lo).all() and (y.highest <= hi).all())

    def test_rises(self):
        a = pd.DataFrame(
            {rna.PANEL: [-2, 5, 1], fit.CG: [1, 5, 0], "CellGemma measured": [1, 2, 3]}
        )
        out = fit.combine(a)
        self.assertEqual(out[fit.PRIME].idxmax(), 1)
        self.assertEqual(out[fit.OBS].idxmin(), 0)
        self.assertAlmostEqual(out[fit.PRIME].iloc[1], 1)

    def test_family(self):
        p = read("../wider_tests/compounds.csv", dtype={"code": str})
        x = read("compounds.csv")
        k, g = fit.joined(p, x)
        y = fit.training(p)
        tr = np.flatnonzero(~p.test.to_numpy())
        self.assertEqual(len(tr), 72)
        self.assertTrue(np.isnan(y[p.test.to_numpy()]).all())
        held = np.r_[np.flatnonzero(x.training_parent), np.arange(20)] + len(p)
        r = fit.ridge_blocks(k, tr, held, g, y)
        for j, i in enumerate(held):
            train = tr[g[tr] != g[i]]
            answer = (
                fit.kernels.ridge(k[np.ix_(train, train)], k[np.ix_([i], train)])
                @ y[train]
            )
            np.testing.assert_allclose(answer, r[[j]], atol=1e-11)
            if x.iloc[i - len(p)].training_parent:
                self.assertLess(len(train), len(tr))

    def test_score(self):
        z = check.reported()
        self.assertEqual(z.key.ne("").sum(), 10)
        self.assertEqual(z.rna_near.eq(True).sum(), 5)
        self.assertEqual(z.rna_exact.eq(True).sum(), 5)
        a = check.sample()
        b = check.sample(True)
        self.assertEqual(a.reported.sum(), 10)
        self.assertEqual(b.reported.sum(), 5)
        self.assertTrue(a[~a.verified].free_peak_min_uM.isna().all())
        self.assertTrue(b.free_peak_min_uM.isna().all())
        self.assertTrue(a.loc[a.credible, "verified"].all())

    def test_replay(self):
        fit.freeze(True)
        check.outcomes(True)
        a = read("results.csv").query("pool=='near'")
        self.assertEqual(set(a.n), {550})
        self.assertEqual(set(a.hits_total), {5})
        self.assertTrue(a.hits.le(a.hits10).all())
        self.assertEqual(set(read("retrieved.csv").groupby("rule").size()), {5})
        decision = json.loads((HERE / "decision.json").read_text())
        self.assertEqual(decision["advance"], all(decision["criteria"].values()))


if __name__ == "__main__":
    unittest.main()
