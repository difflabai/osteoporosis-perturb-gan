import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from allocation import (
    ASSAY,
    CHECKS,
    IMAGE,
    NAMES,
    allocations,
    frozen,
    identities,
    prepare,
)
from imaging import read_lines, reduction


def make_predictions():
    rows = []
    for rule in NAMES:
        if rule == IMAGE:
            continue
        for tag in ["full"] if rule in {"target", "constant"} else CHECKS:
            for i, name in enumerate(ASSAY):
                rows.append(
                    {
                        "name": name,
                        "check": tag,
                        "rule": rule,
                        "score": i if rule != "constant" else 0,
                    }
                )
    return pd.DataFrame(rows), pd.DataFrame(
        {"name": ASSAY, "agonist_drop_pct": [1, 4, 3, 2]}
    )


class TestAllocation(unittest.TestCase):
    def test_tie(self):
        a, b = make_predictions()
        order = prepare(a, b)
        s, p = allocations(order)
        self.assertEqual(s[NAMES["constant"]], [min(identities().values())])
        self.assertEqual(s[NAMES["erosion"]], [identities()["zaprinast"]])
        self.assertEqual(s[NAMES[IMAGE]], [identities()["4-CMTB"]])
        self.assertGreater(p.common.sum(), 0)
        self.assertFalse(order[order.rule.eq("constant")].unique_lead.any())
        self.assertEqual(allocations(prepare(a.iloc[::-1], b.iloc[::-1]))[0], s)

    def test_no_missing(self):
        a, b = make_predictions()
        with self.assertRaises(ValueError):
            prepare(a.iloc[:-1], b)
        with self.assertRaises(ValueError):
            prepare(a, b.iloc[1:])
        with self.assertRaises(ValueError):
            prepare(pd.concat([a, a[:1]]), b)

    def test_lock(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)
            for write in [True, False]:
                frozen(f, "picks.json", {"test": ["x"]}, write)
            with self.assertRaises(ValueError):
                frozen(f, "picks.json", {"test": ["y"]}, True)
            self.assertEqual(
                json.loads((f / "picks.json").read_text()), {"test": ["x"]}
            )
            (f / "outcomes.csv").write_text("locked")
            with self.assertRaises(ValueError):
                frozen(f, "picks.json", {"test": ["x"]}, True)

    def test_digital(self):
        z = np.full((218, 200, 3), 255.0)
        z[210, :, :] = 0
        z[[10, 60, 110, 160, 210], :7, :] = 0
        for x, y in [(40, 110), (100, 135), (160, 120)]:
            z[y, x - 20 : x + 21, 1:] = 0
        base, top, read = read_lines(z)
        self.assertEqual((base, top), (210, 10))
        np.testing.assert_allclose(read, [110, 135, 120])
        point, lo, hi = reduction(base, read[0], read[1])
        self.assertAlmostEqual(point, 25)
        self.assertAlmostEqual(lo, 21)
        self.assertAlmostEqual(hi, 29)
        with self.assertRaises(ValueError):
            reduction(base, base, 120)
        z[135] = 255
        with self.assertRaises(ValueError):
            read_lines(z)


if __name__ == "__main__":
    unittest.main()
