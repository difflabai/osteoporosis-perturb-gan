"""Guard held-out people, equal weighting, tissue separation and biopsy denominators."""

import json
import unittest

import numpy as np
import pandas as pd

from iteration_scope import local_imports

with local_imports():
    import formation_coverage as c
    import formation_eval as e
    import formation_followup as ext
    import formation_human as h
    from formation_profiles import HERE, P, f, frozen, read, stamp


class Formation(unittest.TestCase):
    def test_person_splits(self):
        split = list(f.jobs())
        self.assertEqual(len(split), 20)
        q = read(P / "folds.csv")
        self.assertFalse(q.duplicated(["model", "donor"]).any())
        self.assertEqual(q.donor.nunique(), 20)
        for i in range(5):
            a, b, m, n = split[4 * i : 4 * i + 4]
            self.assertTrue(set(a[1]) < set(b[1]) < set(m[1]))
            self.assertEqual(set(m[1]), set(n[1]))
            for name, train, test, swapped in (a, b, m, n):
                self.assertEqual(set(m[2]), set(test))
                self.assertTrue(set(train).isdisjoint(test))
                self.assertTrue(set(swapped) <= set(train))
                self.assertEqual(len(swapped), 8 if name.endswith("null") else 0)
                self.assertEqual(len(test), 4)
                z = q[q.model == name]
                self.assertEqual(len(z), len(train) + 4)
                self.assertEqual(z.held.sum(), 4)
                self.assertEqual(z.flipped.sum(), len(swapped))
                self.assertFalse((z.held & z.flipped).any())
        self.assertTrue(q[q.held].donor.value_counts().eq(4).all())
        self.assertEqual(len(list((P / "fits").glob("*.npz"))), 40)

    def test_held_rows_and_day_7_cannot_change_the_projection(self):
        x = np.random.default_rng(42).normal(size=(3, 20, 260))
        genes = np.arange(260)
        for j in list(f.jobs())[:4]:
            s, _, mask = f.space(x, genes, j)
            change = x.copy()
            change[:, j[2]] = 5000
            change[1, :, :] = -5000
            z, _, _ = f.space(change, genes, j)
            self.assertEqual(s.signature(), z.signature())
            np.testing.assert_array_equal(s.coord[mask], z.coord[mask])
            self.assertFalse(np.array_equal(s.coord[~mask], z.coord[~mask]))
            np.testing.assert_allclose(np.cov(s.coord[mask].T), np.eye(8), atol=1e-6)
        name, tr, _te, flip = j
        with self.assertRaisesRegex(ValueError, "leak"):
            f.space(x, genes, (name, tr, tr[:1], flip))

    def test_archive_and_seed_means(self):
        history, genes = frozen()
        self.assertEqual(len(genes), 17795)
        self.assertEqual(len(set(genes)), len(genes))
        self.assertEqual(f.receipt(), json.loads((P / "manifest.json").read_bytes()))
        for x in history.values():
            for step in (750, 1500, 3000):
                name = "generated_" + str(step)
                np.testing.assert_array_equal(
                    x[name], (x[name + "_22"] + x[name + "_251"]) / 2
                )
        for folder, base in [
            (P, HERE),
            (ext.OUT, HERE),
            (h.OUT, HERE.parent),
            (c.OUT, HERE),
        ]:
            files = json.loads((folder / "decision.json").read_bytes())["archive"]
            for path, digest in files.items():
                self.assertEqual(stamp(base / path), digest, path)

    def test_two_tissues_and_shared_targets(self):
        x = read(P / "choices.csv")
        self.assertEqual(len(x), 18)
        self.assertFalse(x.duplicated(["method", "tissue", "trial"]).any())
        self.assertTrue(x.choice.eq("teriparatide").equals(x.tissue.eq("formation")))
        for _, g in x.groupby(["method", "tissue"]):
            self.assertEqual(g.first_score.nunique(), 1)
            self.assertEqual(g.second_score.nunique(), 1)
            self.assertEqual(set(g.second), {"alendronate", "risedronate"})

    def test_holdout_and_decision(self):
        a = read(P / "people.csv.gz")
        self.assertFalse(
            a.duplicated(["study", "donor", "day", "size", "method"]).any()
        )
        self.assertEqual(
            a.groupby("study").donor.nunique().to_dict(), {"held": 20, "external": 5}
        )
        metrics, paired = e.summarize(a)
        pd.testing.assert_frame_equal(
            metrics, read(P / "metrics.csv"), check_dtype=False
        )
        pd.testing.assert_frame_equal(paired, read(P / "paired.csv"), check_dtype=False)
        z = read(P / "genes.csv.gz")
        for col in ("predicted", "observed", "agree"):
            z[col] = pd.to_numeric(z[col])
        signs = e.signs(z)
        v = e.verdict(metrics, paired, signs)
        self.assertFalse(v["prefer_generated"])
        self.assertEqual(
            [k for k, b in v["repeatable_direction"].items() if b], ["CTSK"]
        )
        t = signs[
            (signs.method == e.MAIN) & (signs["size"] == "16") & (signs.gene == "PTH1R")
        ]
        self.assertEqual(
            t.set_index(["study", "day"]).matches.to_dict(),
            {
                ("held", 21): 20,
                ("held", 7): 20,
                ("external", 14): 4,
                ("external", 7): 5,
            },
        )
        self.assertTrue(signs[signs.gene.isin(["CALCR", "SOST"])].matches.isna().all())

    def test_specimens_are_not_counted_again(self):
        q = read(ext.OUT / "profiles.csv")
        t = read(ext.OUT / "targets.csv")
        for col in ("predicted", "observed", "agree"):
            t[col] = pd.to_numeric(t[col])
        s = read(ext.OUT / "series.csv")
        self.assertTrue(s["sample"].is_unique)
        self.assertEqual(s.specimen.nunique(), 14)
        self.assertEqual(s[s.included].specimen.nunique(), 9)
        self.assertFalse(q.duplicated(["arm", "day", "specimen", "method"]).any())
        a, b = ext.summarize(q, t)
        self.assertEqual(
            ext.decision(a, b),
            {"edge": False, "magnitude": False, "pth21": True, "pth7": True},
        )
        p = b[
            (b.arm == "original")
            & (b.day == 21)
            & (b.method == "generated")
            & (b.gene == "PTH1R")
        ].set_index("subset")
        self.assertEqual(p.at["all", "up"], 8)
        self.assertEqual(p.at["all", "pth_larger"], 5)
        self.assertEqual(p.at["same_batch", "n"], 6)


class Biopsy(unittest.TestCase):
    def test_ties_and_resampling(self):
        y = np.array([1, 0, 0, 1, 1])
        x = np.array([1, 3, 1, 3, 0])
        data = h.patterns(y)
        a, p = h.compare(x, 1, data)
        b, q = h.compare(x, -1, data)
        self.assertEqual((a["ties"], a["matches"], a["pairs"]), (2, 2, 6))
        self.assertAlmostEqual(a["fraction"] + b["fraction"], 1)
        np.testing.assert_allclose(p + q, 1)
        self.assertEqual(a["p"], b["p"])
        self.assertEqual(len(p), 5000)
        self.assertEqual(data[2].shape, (10000, 5))
        np.testing.assert_array_equal(data[2].sum(axis=1), 3)

    def test_biopsy_scores_from_individual_people(self):
        u = read(h.OUT / "individual.csv")
        t = read(h.OUT / "metrics.csv")
        pairs = read(h.OUT / "paired.csv")
        self.assertFalse(u.duplicated(["series", "scale", "sample"]).any())
        self.assertEqual(len(u), 2 * (30 + 30 + 39))
        for (name, scale), group in u.groupby(["comparison", "scale"]):
            q = t[(t.comparison == name) & (t.scale == scale)]
            self.assertEqual(len(q), 17)
            for row in q.itertuples():
                v = group[row.method]
                a = v[group.treated == 1].to_numpy()
                b = v[group.treated == 0].to_numpy()
                x = np.subtract.outer(a, b) * (1 if name == "estradiol" else -1)
                wins = (x > 0).sum() + 0.5 * (x == 0).sum()
                self.assertAlmostEqual(wins, row.matches)
                self.assertAlmostEqual(wins / x.size, row.fraction)
                self.assertEqual(x.size, 380 if name == "estradiol" else 225)
        self.assertFalse(h.decision(t, pairs)["replace_markers"])
        self.assertEqual(
            h.receipt(), json.loads((h.OUT / "decision.json").read_bytes())["archive"]
        )

    def test_exact_coverage(self):
        m = h.models()
        self.assertEqual(set(c.check_shared(m)) - set(c.SHARED), {"SP7", "IBSP"})
        with self.assertRaises(ValueError):
            c.check_shared(m.drop("ALPL"))
        t = read(c.OUT / "metrics.csv")
        p = read(c.OUT / "paired.csv")
        self.assertEqual(
            c.decision(t, p), {"gap_with_same_genes": True, "prefer_generated": False}
        )
        self.assertEqual(len(t), 6 * (7 + 6 * 5))
        q = t[(t.omit == "none") & (t.scale == "original")]
        for name, expect in [
            ("centrifuged", [118, 197, 199, 207, 209]),
            ("estradiol", [191, 185, 184, 233, 229]),
        ]:
            z = q[q.comparison.eq(name)].set_index("method")
            self.assertEqual(
                z.loc[
                    ["broad", "eight", "six", "direct", "generated"], "matches"
                ].tolist(),
                expect,
            )
        c.run(None, True)


if __name__ == "__main__":
    unittest.main()
