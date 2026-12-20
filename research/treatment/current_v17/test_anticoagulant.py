"""Check registry group IDs, overlapping labels and drug forms separately."""

import json
import unittest
from copy import deepcopy

import anticoagulant as a
import anticoagulant_chart as chart


class Diagnostics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = json.loads((a.OUT / "registry.json").read_bytes())

    def test_groups_and_denominators(self):
        totals = 0
        for key, study in self.records.items():
            t, g, h = a.counts(study)
            totals += sum(row["at_risk"] for row in g)
            self.assertTrue(all(row["affected"] is not None for row in t))
            for row in h:
                self.assertLess(row["low"], row["difference_per_1000"])
                self.assertGreater(row["high"], row["difference_per_1000"])
            if key == a.INDEX:
                self.assertEqual(
                    [
                        (v["treated"], v["treated_n"], v["warfarin"], v["warfarin_n"])
                        for v in h
                        if v["label"] == "hip"
                    ],
                    [(8, 5983, 3, 5998), (8, 6059, 3, 5998), (16, 12042, 3, 5998)],
                )
        self.assertEqual(totals, 71442)

    def test_change_group_order(self):
        key = "NCT00781391"
        s = deepcopy(self.records[key])
        for f in s["serious"]:
            f["stats"].reverse()
        self.assertEqual(a.counts(s), a.counts(self.records[key]))
        s["groups"][0]["title"] = "Edoxaban"
        with self.assertRaises(ValueError):
            a.counts(s)

    def test_unreported_not_zero(self):
        s = deepcopy(self.records[a.INDEX])
        s["serious"] = [
            v for v in s["serious"] if v["term"].casefold() != "hip fracture"
        ]
        _, t, c = a.counts(s)
        self.assertIsNone(t[0]["hip"])
        self.assertIsNone(c[-3]["low"])
        self.assertIsNone(c[-3]["union_diff_max"])
        self.assertEqual(c[1]["treated"], 1)
        self.assertEqual(c[4]["treated"], 0)

    def test_duplicate(self):
        s = deepcopy(self.records[a.INDEX])
        s["serious"].append(
            next(e for e in s["serious"] if e["term"] == "Hip fracture")
        )
        with self.assertRaises(ValueError):
            a.counts(s)

    def test_wrong_totals(self):
        s = deepcopy(self.records[a.INDEX])
        s["groups"][0]["seriousNumAtRisk"] += 1
        with self.assertRaises(ValueError):
            a.counts(s)

    def test_bounds_and_cis(self):
        self.assertEqual(a.bounds([4, 2, 2], 6), (4, 6))
        self.assertEqual(a.bounds([8, 1, 4], 5983), (8, 13))
        from statsmodels.stats.proportion import confint_proportions_2indep

        for s in self.records.values():
            for v in a.counts(s)[2]:
                ci = confint_proportions_2indep(
                    v["treated"],
                    v["treated_n"],
                    v["warfarin"],
                    v["warfarin_n"],
                    method="newcomb",
                )
                self.assertAlmostEqual(v["low"], ci[0] * 1000)
                self.assertAlmostEqual(v["high"], ci[1] * 1000)

    def test_population(self):
        rates = a.read_rates(self.records[a.INDEX])
        self.assertEqual(sum(q["randomized"] for q in rates[:3]), 18113)
        self.assertEqual(
            [q["annual_percent"] for q in rates], [1.54, 1.11, 1.71, 2.99, 3.55, 3.81]
        )
        s = deepcopy(self.records[a.INDEX])
        s["rates"][0]["unitOfMeasure"] = "Percent"
        with self.assertRaises(ValueError):
            a.read_rates(s)

    def test_forms(self):
        info = a.labs()
        self.assertNotEqual(info["structure"], info["converted"])
        self.assertEqual(info["label"], "dabigatran etexilate")
        self.assertEqual(
            [v["warning"] for v in info["image"]], ["1", "0", "0", "0", "0", "0"]
        )
        peak = a.exposure()[1]
        self.assertAlmostEqual(peak["total_uM"], 0.371148, places=5)
        self.assertAlmostEqual(peak["free_hi_uM"], 0.244958, places=5)
        self.assertGreater(peak["nominal_1_over_hi"], 4)
        self.assertEqual(a.exposure()[2]["stat"], "Q3")

    def test_chart(self):
        self.assertEqual(chart.chart(), chart.OUTPUT.read_text())
        self.assertEqual(chart.chart().count("<circle"), 4)


if __name__ == "__main__":
    unittest.main()
