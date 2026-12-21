"""Exercise selection, missing records and exact comparisons without new outcome data."""

import unittest
from itertools import combinations
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.stats import hypergeom

from iteration_scope import local_imports

with local_imports():
    import pressure_evaluate as report
    import pressure_meps as me
    import pressure_nhanes as nh
    import pressure_trial as t
    from pressure_rank import AML, CLT, HCT, LIS, MAIN, PRIOR, choose
    from pressure_survey import BLOCK


def groups():
    return [
        {"id": g, "title": h}
        for g, h in zip(["EG001", "EG000"], t.STUDIES[t.PRIMARY][2:], strict=True)
    ]


def sample():
    return {
        "eventGroups": groups(),
        "seriousEvents": [
            {
                "term": t.HIP,
                "stats": [
                    {
                        "groupId": "EG000",
                        "numEvents": 33,
                        "numAffected": 2,
                        "numAtRisk": 20,
                    },
                    {
                        "groupId": "EG001",
                        "numEvents": 80,
                        "numAffected": 6,
                        "numAtRisk": 22,
                    },
                ],
            }
        ],
    }


class Trial(unittest.TestCase):
    def test_named_arms_and_people(self):
        q = t.records(sample(), t.PRIMARY).set_index("term")
        self.assertEqual(
            q.loc[t.HIP, ["hctz", "n_hctz", "amlodipine", "n_amlodipine"]].tolist(),
            [6, 22, 2, 20],
        )
        self.assertEqual(q.loc["Fall", "status"], "missing")
        self.assertEqual(q.loc[t.DEATHS, "status"], "missing")
        self.assertTrue(pd.isna(q.loc["Fall", "hctz"]))

    def test_zero_and_missing(self):
        self.assertEqual(t.exact(0, 2, 0, 2)["status"], "uninformative")
        self.assertEqual(t.exact(2, 2, 2, 2)["status"], "uninformative")
        self.assertEqual(t.exact(0, None, 1, 4)["status"], "missing")
        self.assertTrue(np.isinf(t.exact(2, 18, 0, 18)["high"]))
        with self.assertRaises(ValueError):
            t.exact(-2, 3, 0, 3)

    def test_no_duplicate(self):
        e = sample()
        e["seriousEvents"] *= 2
        with self.assertRaises(ValueError):
            t.records(e, t.PRIMARY)
        e = sample()
        e["seriousEvents"][0]["stats"] *= 2
        with self.assertRaises(ValueError):
            t.records(e, t.PRIMARY)

    def test_metadata(self):
        e = sample()
        date, period = t.STUDIES[t.PRIMARY][:2]
        e["timeFrame"] = period
        root = {
            "protocolSection": {
                "identificationModule": {"nctId": t.PRIMARY},
                "statusModule": {"lastUpdatePostDateStruct": {"date": date}},
            },
            "resultsSection": {"adverseEventsModule": e},
        }
        t.verify(root, t.PRIMARY)
        e["eventGroups"][0]["title"] = "different study drug"
        with self.assertRaises(ValueError):
            t.verify(root, t.PRIMARY)

    def test_exact_small_table(self):
        x = t.exact(2, 8, 4, 6)
        y = t.exact(4, 6, 2, 8)
        self.assertAlmostEqual(
            x["p"], min(1.0, 2 * sum(hypergeom.pmf(np.arange(3), 14, 6, 8)))
        )
        self.assertAlmostEqual(x["odds"] * y["odds"], 1.0, places=6)
        self.assertAlmostEqual(x["low"] * y["high"], 1.0, places=6)
        self.assertAlmostEqual(x["per1000"], -y["per1000"])

    def test_union_bounds_by_enumeration(self):
        for n, u, v in [(5, 1, 2), (7, 5, 5), (3, 0, 3)]:
            a = pd.DataFrame(
                {
                    "term": t.BOTH,
                    "hctz": [u, v],
                    "amlodipine": [v, u],
                    "n_hctz": n,
                    "n_amlodipine": n,
                }
            )
            row = t.overlap(a, t.BOTH)
            unions = [len(set(range(u)) | set(y)) for y in combinations(range(n), v)]
            self.assertEqual(row["min_hctz"], min(unions))
            self.assertEqual(row["max_amlodipine"], max(unions))
            self.assertAlmostEqual(
                row["high_per1000"], 1000 * (max(unions) - min(unions)) / n
            )
            a.loc[0, "n_hctz"] += 1
            self.assertEqual(t.overlap(a, t.BOTH)["status"], "incompatible")

    def test_grades(self):
        for a, b, winner in [(0, 11, HCT), (15, 1, AML), (1, 1, None)]:
            z = t.outcome(SimpleNamespace(**t.exact(a, 30, b, 30)))
            self.assertEqual(
                {k for k, v in z.items() if v == "pass"},
                set() if winner is None else {winner},
            )
            self.assertEqual(
                list(z.values()).count("unknown"), 2 if winner is None else 0
            )
        np.testing.assert_allclose(t.holm([0.02, 0.01, 1, 0.03]), [0.06, 0.04, 1, 0.06])

    def test_ties(self):
        data = pd.DataFrame({"key": range(4), "drug": [LIS, AML, HCT, CLT]})
        data[MAIN] = 1.0
        data[PRIOR] = data.drug.isin([HCT, CLT]).astype(int)
        q = choose(data)
        self.assertTrue(q.loc[q.method.eq(MAIN), "tie"].all())
        self.assertEqual(q.loc[q.method.eq(MAIN), "choice"].iloc[0], AML)


class Surveys(unittest.TestCase):
    def test_combinations_and_durations(self):
        drugs = [
            HCT,
            AML,
            LIS,
            "LISINOPRIL; HYDROCHLOROTHIAZIDE",
            HCT,
            LIS,
            "METOLAZONE",
            AML,
            HCT,
            "BENAZEPRIL",
            LIS,
            "NIFEDIPINE",
            HCT,
        ]
        v = pd.DataFrame(
            {"RXDDRUG": drugs, "RXDDAYS": [365] * 12 + [364], "RXDCOUNT": 2},
            index=[1, 2, 3, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9],
        )
        r = nh.exposure(v)
        self.assertEqual(set(r.index), {1, 2, 3, 7, 8})
        self.assertFalse(r.loc[[1, 2, 3], ["thiazide", "ace", "ccb"]].any().any())
        self.assertEqual(r.loc[7, "ace"], 1)
        self.assertEqual(r.loc[8, "ccb"], 1)
        self.assertIsNot(nh.compare, me.fx.previous)

    def test_groups_exclude_panel(self):
        for r in me.groups().itertuples():
            names = set(
                (r.reference + " " + r.others + " " + r.extra_exclusions).split()
            )
            if r.group != "bp":
                self.assertFalse(names & BLOCK)
            else:
                self.assertEqual(names, BLOCK)

    def test_baseline(self):
        v = pd.DataFrame(
            {
                "DUPERSID": list("abcdef"),
                "PANEL": 1,
                "age": 71,
                "year": 2021,
                "fracture": [0, 0, 0, 0, 0, 1],
                "SEX": 2,
                "bone": 0,
                "HIBPDXY1": 1,
                "diabetes": 1,
                "CHOLDXY1": 1,
                "ARTHDXY1": 1,
            }
        )
        purchases = pd.DataFrame(
            {
                "DUPERSID": list("aabbcddef"),
                "PANEL": 1,
                "PURCHRD": 1,
                "RXBEGYRX": 2018,
                "PCIMPFLG": 1,
                "drug": [
                    HCT,
                    HCT,
                    LIS,
                    "nifedipine",
                    AML,
                    HCT,
                    LIS,
                    HCT + "-" + LIS,
                    AML,
                ],
            }
        )
        s = me.users(v, purchases).set_index("DUPERSID")
        self.assertEqual(set(s.index), set("abc"))
        self.assertEqual(s.loc["a", "orders"], 2)
        self.assertEqual(s.loc["b", "uses_calcium"], 1)
        self.assertFalse(s.loc[["a", "c"], "uses_calcium"].any())
        self.assertFalse(s.uses_ace.any())
        self.assertNotIn("uses_bp", s)

    def test_four_holm_slots(self):
        def table(kind, n):
            return pd.DataFrame(
                [
                    {
                        "kind": kind,
                        "first": HCT,
                        "second": k,
                        "check": c,
                        "first_n": 100,
                        "second_n": 110,
                        "unadjusted": 0.01,
                        "difference": 0.02,
                        "low": 0.01,
                        "high": 0.03,
                        "p": 0.01,
                        "decision": "comparable"
                        if k == LIS and kind == "NHANES"
                        else "few outcomes",
                    }
                    for k in [LIS, AML]
                    for c in ["main", *map(str, range(n - 1))]
                ]
            )

        s = report.surveys(table("MEPS", 7), table("NHANES", 3))
        self.assertEqual(s.holm.tolist(), [1.0, 1.0, 0.04, 1.0])
        self.assertEqual(s.sign.notna().sum(), 1)


if __name__ == "__main__":
    unittest.main()
