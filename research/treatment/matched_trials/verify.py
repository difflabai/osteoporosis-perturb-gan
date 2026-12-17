"""Offline mathematical and source consistency tests."""

import math
import unittest

from analysis_core import Z, average, read, study


class Checks(unittest.TestCase):
    def test_two_study_formula(self):
        a = study("one", "x", "dose", 1, 1 - Z, 1 + Z)
        b = study("two", "x", "dose", 5, 5 - Z, 5 + Z)
        result = average("x", [a, b])
        self.assertAlmostEqual(result["common"], 3)
        self.assertAlmostEqual(result["common_high"], 3 + Z / math.sqrt(2))
        self.assertAlmostEqual(result["tau_squared"], 7)
        self.assertAlmostEqual(result["varying_high"], 3 + 2 * 12.706204736, places=6)
        with self.assertRaises(ValueError):
            average("x", [a, a])
        with self.assertRaises(ValueError):
            average("x", [a, {**b, "strength": "other"}])

    def test_on_log_scale(self):
        a = study("one", "x", "dose", 0.5, 0.25, 1.0, "ratio")
        b = study("two", "x", "dose", 2.0, 1.0, 4.0, "ratio")
        result = average("x", [a, b])
        self.assertAlmostEqual(result["common"], 1)
        self.assertAlmostEqual(result["first_vs_second"], 0.25)
        self.assertAlmostEqual(result["common_high"] * result["common_low"], 1.0)

    def test_results(self):
        output = read("combined.csv")
        for r in output:
            group = [
                {
                    **s,
                    "analysis_value": float(s["analysis_value"]),
                    "standard_error": float(s["standard_error"]),
                }
                for s in read("effects.csv")
                if s["outcome"] == r["outcome"] and s["strength"] == r["strength"]
            ]
            result = average(r["outcome"], group)
            for field in (
                "common",
                "common_high",
                "common_low",
                "varying",
                "varying_high",
                "varying_low",
                "tau_squared",
                "q",
            ):
                self.assertTrue(
                    math.isclose(
                        result[field], float(r[field]), abs_tol=3e-6, rel_tol=1e-6
                    )
                )
        self.assertEqual(len(read("picks.csv")), 33)

    def test_forms(self):
        rows = [
            r for r in read("form.csv") if r["trial"] in ("NCT00348309", "NCT00348140")
        ]
        self.assertEqual(len(rows), 6)
        self.assertEqual(sum(int(r["people"]) for r in rows), 2947)
        self.assertEqual(sum(int(r["any_fracture"]) for r in rows), 93)
        for r in read("ranges.csv"):
            self.assertEqual(
                not r["lowest_possible_difference"],
                not r["highest_possible_difference"],
            )
            if r["category"] == "other" and r["family"] == "fractures":
                self.assertEqual(r["lowest_possible_difference"], "")
        for r in read("absolute.csv"):
            self.assertLess(float(r["low_per_1000"]), 0)
            self.assertGreater(float(r["high_per_1000"]), 0)
        self.assertEqual(len(read("effects.csv")), 4)

    def test_zero_counts_and_symmetry(self):
        from risk import difference, wilson

        self.assertAlmostEqual(wilson(0, 100)[1], 0.0369935, places=6)
        zero = difference(0, 100, 3, 105)
        self.assertAlmostEqual(zero[0], -3 / 105)
        self.assertTrue(zero[1] < zero[0] < zero[2])
        reverse = difference(3, 105, 0, 100)
        self.assertAlmostEqual(reverse[1], -zero[2])
        self.assertAlmostEqual(reverse[2], -zero[1])
        with self.assertRaises(ValueError):
            wilson(8, 4)


if __name__ == "__main__":
    unittest.main()
