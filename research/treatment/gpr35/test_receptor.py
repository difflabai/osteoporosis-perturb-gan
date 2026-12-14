"""Regression checks for chemical identity, endpoint direction, and reserved labels."""

import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from evaluate import measured, uncertainty
from rank import acid_groups
from records import standardize, training


class TestReceptor(unittest.TestCase):
    def test_salts_and_isomers(self):
        self.assertEqual(standardize("CC(=O)[O-].[Na+]")[0], standardize("CC(O)=O")[0])
        a, b = standardize("C[C@H](O)CC"), standardize("C[C@@H](O)CC")
        self.assertEqual(a[0], b[0])
        self.assertNotEqual(a[1], b[1])
        self.assertEqual(2, acid_groups("OC(=O)CCC(=O)O"))
        self.assertEqual(0, acid_groups("CC(=O)OC"))

    def test_censoring(self):
        x = pd.DataFrame(
            {
                "key": list("aabbcdd"),
                "standard_relation": ["=", ">", "=", ">", ">", "=", "="],
                "value": [1, 10000, 1001, 4000, 1, 1000, 1000],
            }
        )
        y = measured(x, "dose").set_index("key")
        self.assertEqual(
            y.endpoint.to_dict(),
            {"a": "unknown", "b": "miss", "c": "unknown", "d": "hit"},
        )
        self.assertTrue(np.isnan(y.loc["a", "effect_for_rank"]))

    def test_unchanged_fit(self):
        x = pd.DataFrame(
            {
                "key": list("abc"),
                "activity_id": [1, 2, 3],
                "name": list("ABC"),
                "parent": ["C", "CC", "CCC"],
                "molecule_chembl_id": list("XYZ"),
                "status": ["eligible"] * 3,
                "split": ["training", "dose", "library"],
            }
        )
        raw = pd.DataFrame(
            {
                "activity_id": [1, 2, 3],
                "standard_value": [100, 11, 25],
                "standard_relation": ["="] * 3,
            }
        )
        with patch("records.source", return_value=raw):
            a = training(Path("."), x)
            raw.loc[1:, "standard_value"] = [400000, -2]
            pd.testing.assert_frame_equal(a, training(Path("."), x))
        self.assertEqual(a.key.tolist(), ["a"])

    def test_all_one_cluster(self):
        x = pd.DataFrame(
            {
                "rule": ["a", "a", "b", "b"],
                "key": list("abac"),
                "cluster": [1] * 4,
                "selected": [True] * 4,
                "endpoint": ["hit", "hit", "hit", "miss"],
            }
        )
        diff = uncertainty(x, "a", "b")
        self.assertEqual(diff["extra_hits"], 1)
        self.assertEqual(diff["overlap"], 1)
        self.assertTrue(np.isnan(diff["lower"]))


if __name__ == "__main__":
    unittest.main()
