"""Small synthetic checks for the prescription and survey calculations."""

import unittest

import numpy as np
import pandas as pd

from compare import adjusted, ess, summary
from survey import exposure, transport_zeros


class SurveyChecks(unittest.TestCase):
    def test_exam_zeros(self):
        frame = pd.DataFrame({"WTMEC2YR": [np.nan, 0, 2.0**-260, 35.5]})
        values = transport_zeros(frame).WTMEC2YR
        self.assertEqual(values.gt(0).tolist(), [False, False, False, True])
        self.assertTrue(pd.isna(values.iloc[0]))

    def test_prescription_rules(self):
        records = pd.DataFrame(
            [
                (1, "Losartan", 365),
                (1, "ATENOLOL; CHLORTHALIDONE", 5),
                (2, "LOSARTAN", 364),
                (3, "LISINOPRIL", 77777),
                (4, "VALSARTAN", 99999),
                (5, "HYDROCHLOROTHIAZIDE; LOSARTAN", 700),
                (6, "Losartan", 550),
                (6, "LISINOPRIL", 20),
                (7, "CANDESARTAN", 500),
                (8, "LISINOPRIL", 500),
                (9, "LOSARTAN", 400),
                (9, "AMLODIPINE; BENAZEPRIL", 100),
                (10, "LOSARTAN", 400),
                (10, "ALISKIREN", 10),
            ],
            columns=["id", "RXDDRUG", "RXDDAYS"],
        ).set_index("id")
        records["RXDCOUNT"] = records.groupby(level=0).RXDDRUG.transform("size")
        selected = exposure(records)
        self.assertEqual(
            selected.arm.to_dict(), {1: "LOSARTAN", 7: "OTHER_ARB", 8: "LISINOPRIL"}
        )
        self.assertEqual(
            selected.loc[1, ["rx_count", "beta", "thiazide"]].tolist(), [2, 1, 1]
        )
        self.assertAlmostEqual(selected.loc[1, "log_days"], np.log(365))

    def test_empty_primary_units_count(self):
        frame = pd.DataFrame({"cluster": ["a", "a", "b", "c"]})
        design = pd.DataFrame({"stratum": [1, 1, 2, 2]}, index=list("abcd"))
        totals = summary(frame, design, "toy", 0, np.array([2, -1, 2, -3]))
        # Contributions of (1,2), (-3,0) give (1 - 2)^2 + (-3 - 0)^2.
        self.assertAlmostEqual(totals["se"], np.sqrt(10))
        self.assertEqual(totals["df"], 2)
        self.assertAlmostEqual(ess(np.array([1, 1, 1])), 3)

    def test_sign_and_scale(self):
        rng = np.random.default_rng(115)
        frame = pd.DataFrame(
            {
                "age": rng.normal(65, 5, 100),
                "female": rng.binomial(1, 0.4, 100),
                "BMXBMI": rng.normal(25, 2, 100),
                "cycle": ["D", "F"] * 50,
                "cluster": np.repeat(list("abcd"), 25),
            }
        )
        design = pd.DataFrame({"stratum": [1, 1, 2, 2]}, index=list("abcd"))
        arm = rng.binomial(1, 0.3, 100)
        y = (
            0.8
            + 0.027 * arm
            + 0.012 * frame.age.to_numpy()
            - 0.05 * frame.female.to_numpy()
        )
        result = adjusted(frame, design, arm, y, rng.uniform(0.1, 2, len(arm)))
        self.assertAlmostEqual(result["contrast"], 0.027)


if __name__ == "__main__":
    unittest.main()
