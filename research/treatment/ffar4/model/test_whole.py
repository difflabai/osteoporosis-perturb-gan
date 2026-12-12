import unittest

import numpy as np
import pandas as pd

from whole import METHODS, build


def toy(names):
    return pd.DataFrame(
        {
            p + "-" + m: [i + 1.0, 7.0]
            for i, p in enumerate(names)
            for m in METHODS.values()
        },
        index=["K", "S"],
    )


class TestWhole(unittest.TestCase):
    def test_vector_sum_first(self):
        x = toy(["fold0", "fold1", "fold2"])
        x["fold2-empirical"] = [50.0, -32.0]
        out = build("osteoclast", x, ["day9", "oc_like"])
        for methods in out.values():
            np.testing.assert_allclose(methods["whole_v17"].values, [-2, -7])
            np.testing.assert_allclose(methods["whole_empirical"].values, [-53 / 3, 6])

    def test_pair_conditioning(self):
        names = ["pair" + str(i) for i in range(4)]
        z = toy(names)
        out = build("basal", z, list(reversed(names)))
        for i, k in enumerate(names):
            for v in out[k].values():
                np.testing.assert_array_equal(v, [-(i + 1), -7])

    def test_missing(self):
        x = toy(["fold0", "fold1", "fold2"])
        with self.assertRaises(ValueError):
            build("osteoclast", x.iloc[:, :-1], ["day9", "oc_like"])
        with self.assertRaises(ValueError):
            build("osteoclast", x, ["day9", "extra"])
        with self.assertRaises(ValueError):
            build("osteoclast", pd.concat([x, x]), ["day9", "oc_like"])


if __name__ == "__main__":
    unittest.main()
