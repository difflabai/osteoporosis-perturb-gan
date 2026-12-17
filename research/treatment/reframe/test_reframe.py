"""Recheck constrained comparisons on the archived drug-level data without external downloads."""

import contextlib
import io
import itertools
import unittest
from xml.etree import ElementTree

import numpy as np
import pandas as pd

import compare
import display
import judge
import masks
import response
import shortlist
from common import HERE, OLD, ROOT, rankable, read, registry, save


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q = read(HERE / "medicines.csv")
        cls.local = cls.q[cls.q.group.ne("outside")]
        cls.add = cls.q[cls.q.group.eq("added")]

    def test_registries(self):
        allrows = registry()
        self.assertEqual((len(allrows), allrows.inchikey.nunique()), (12377, 11786))
        self.assertEqual(allrows.metadata.sum(), 11642)
        panel = rankable()
        self.assertTrue(panel.key.is_unique)
        self.assertTrue(panel.groupby("family").fold.nunique().eq(1).all())
        self.assertEqual((len(self.local), len(self.q)), (329, 593))
        self.assertEqual(len(self.add), 143)
        known = self.local.set_index("key").result.sort_index()
        pd.testing.assert_series_equal(
            known,
            read(ROOT / "parent_levels/current.csv")
            .set_index("key")
            .result.sort_index(),
        )

    def test_frozen(self):
        with contextlib.redirect_stdout(io.StringIO()):
            shortlist.run(True)
        for size in (25, 50, 75, 100):
            x, _ = shortlist.fit_features(size)
            self.assertEqual(x.target.count(), 406)
            self.assertTrue(x.fold.lt(0).equals(x.role.eq("listed")))
            self.assertFalse(x.loc[x.fold.lt(0), "target"].notna().any())
            self.assertTrue(x.groupby("family").fold.nunique().eq(1).all())

    def test_directions(self):
        m = np.array(
            [
                [1.0, 2.0, 3.0, 4.0],
                [6.0, 4.0, 3.0, 0.0],
                [4.0, 4.0, 4.0, 4.0],
                [6.0, np.nan, 4.0, 2.0],
            ]
        )
        r, n = response.opposition(m, [1.0, 2.0, 3.0, 4.0])
        self.assertAlmostEqual(r[0], -1.0)
        self.assertGreater(r[1], 0)
        self.assertTrue(np.isnan(r[2]))
        self.assertEqual(n[3], 3)
        self.assertAlmostEqual(r[3], -np.corrcoef([6, 4, 2], [1, 3, 4])[0, 1])
        self.assertEqual(sum(read(HERE / "orientation.csv").verified), 255948)
        self.assertEqual(sum(read(HERE / "orientation.csv").other), 0)

    def test_missing_cutoff(self):
        u = np.tile(np.arange(958, dtype=float), (3, 1))
        a = pd.DataFrame(
            {
                k: -u[0]
                for k in ["direct", "separate", "external", "copd", "bone", "alz"]
            }
        )
        u[0, 863:] = np.nan
        u[1, 862:] = np.nan
        u[2] = 4.0
        z = response.score(
            pd.DataFrame({"CID": [1, 2, 3]}), a, u, np.full_like(u, 0.01)
        )
        self.assertEqual(z.eligible.tolist(), [True, False, False])
        self.assertTrue(np.isnan(z.direct.iloc[1]))

    def test_count_drugs_once(self):
        d = read(HERE / "development_ids.csv")
        g = response.drug_scores(d)
        save("thresholds.csv", response.calibration(g), True)
        for group in ["development", "listed"]:
            ids = read(HERE / (group + "_ids.csv"))
            self.assertTrue(ids.groupby("key").partial.nunique().eq(1).all())
            self.assertFalse(ids[~ids.metadata].eligible.any())
            self.assertTrue(ids.eligible.equals(ids.genes.ge(863)))
            calc = response.apply(
                response.drug_scores(ids), read(HERE / "thresholds.csv")
            )
            save(group + ".csv", calc, True)

    def test_newly_measured(self):
        self.assertEqual(self.add.ids.count(), 135)
        self.assertEqual(self.add.hit.count(), 100)
        self.assertEqual(self.add.hit.sum(), 9)
        self.assertEqual(self.add.role.eq("listed").mul(self.add.hit.notna()).sum(), 77)
        self.assertEqual(self.local.hit.count(), 221)
        self.assertEqual(self.local.repeat.count(), 121)
        self.assertEqual(self.local.repeat.sum(), 4)
        self.assertEqual(self.local.pair_min.count(), 27)
        self.assertEqual(self.local.pair_max.count(), 29)
        self.assertEqual(self.local.pair_max.sum(), 0)
        self.assertEqual(self.local.both_genes.sum(), 6)
        self.assertTrue(
            self.local.loc[self.local.both_genes.eq(1), "blood"]
            .isin(["Above estimate", "Unknown"])
            .all()
        )

    def test_messages(self):
        old = read(HERE / "old_levels.csv")
        for name, n in [("linezolid", 5), ("probenecid", 6)]:
            x = old[old.name.eq(name)]
            self.assertEqual(len(x), n)
            self.assertTrue(x.old_direct.lt(0).all())
        first = self.q.set_index("name").loc["secnidazole"]
        self.assertGreater(first.old_direct, OLD)
        self.assertLess(first.direct, 0)
        self.assertEqual(first.blood, "Within lower estimate")
        self.assertEqual(round(first.prism_pct), 27)
        self.assertEqual(display.values(), [143, 100, 9, 2, 0])
        self.assertEqual(ElementTree.fromstring(display.svg()).attrib["role"], "img")
        self.assertIn("second-lab", display.note(first.key))
        self.assertIn("above the blood estimate", display.note("CHEMBL107"))

    def test_sparse(self):
        m = read(HERE / "missing_listed.csv").drop_duplicates("key")
        self.assertEqual((len(m), m.meets.sum(), m.strict.sum()), (136, 6, 6))
        for drug, n, found, errors in [
            ("azacitidine", 561, 30, 14),
            ("alpelisib", 740, 35, 11),
            ("talazoparib", 796, 35, 6),
        ]:
            row = m[m.name.eq(drug)].iloc[0]
            self.assertEqual(
                (row.genes, row.recovered, row.false_alarms), (n, found, errors)
            )
            self.assertAlmostEqual(
                row.precision_low, masks.wilson(found, found + errors)
            )
            self.assertEqual(row.meets, drug == "talazoparib")
        self.assertTrue(m.loc[~m.meets, "estimate"].isna().all())
        self.assertTrue(self.q.loc[self.q.estimate.notna(), "hit"].isna().all())

    def test_medicine_ids_and_units(self):
        pk = read(HERE / "extra_peaks.csv").groupby("name").lab_over_reported.min()
        self.assertAlmostEqual(pk.podofilox, 10 * 414.41 / 17)
        self.assertAlmostEqual(pk.umeclidinium, 10 * 428.596 * 1000 / 300.79)
        self.assertTrue(np.isnan(pk.eugenol))
        raw = read(HERE / "six_levels.csv")
        let = raw[raw.exact & ~raw.control]
        self.assertEqual(set(let.name), {"letrozole"})
        self.assertEqual(let.plate.nunique(), 1)
        self.assertEqual(len(let), 12)
        self.assertTrue(let.groupby("level").size().eq(2).all())
        self.assertEqual(let.old_cut.sum(), 0)
        self.assertTrue(raw[raw.control].old_cut.any())

    def test_missing_shared_choices(self):
        # Compare the formula with all feasible assignments, including the shared unknowns.
        m = read(HERE / "results_per_pick.csv").query("scope=='added'")
        bounds = read(HERE / "differences.csv").query(
            "scope=='added' and method=='Three neighbors'"
        )
        for r in bounds.itertuples():
            t = m[m.method.isin([r.leader, r.method])]
            labels = t.drop_duplicates("key").set_index("key").hit.to_dict()
            unknown = [k for k, v in labels.items() if pd.isna(v)]
            ids = [list(t.loc[t.method.eq(n), "key"]) for n in [r.leader, r.method]]
            values = []
            for comb in itertools.product((0, 1), repeat=len(unknown)):
                labels.update(zip(unknown, comb, strict=True))
                values.append(
                    sum(labels[k] for k in ids[0]) - sum(labels[k] for k in ids[1])
                )
            self.assertEqual((min(values), max(values)), (r.least, r.most))
            self.assertLessEqual(r.most, 0)

    def test_replay(self):
        with contextlib.redirect_stdout(io.StringIO()):
            compare.main(True)
            judge.main(True)


if __name__ == "__main__":
    unittest.main()
