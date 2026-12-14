from unittest import TestCase

import pandas as pd

from symbol_check import PAIR, RESORPTION, mapped, verify_keys


class TestSymbols(TestCase):
    def test_single_name(self):
        self.assertEqual(mapped(RESORPTION), RESORPTION)
        old = [PAIR[x][0] if x in PAIR else x for x in RESORPTION]
        self.assertEqual(mapped(old), old)
        with self.assertRaises(ValueError):
            mapped(old + ["DCSTAMP"])
        with self.assertRaises(ValueError):
            mapped(old[1:])

    def test_former(self):
        h = pd.DataFrame(
            [
                {
                    "symbol": x,
                    "prev_symbol": y + "|X",
                    "hgnc_id": z,
                    "status": "Approved",
                }
                for x, (y, z) in PAIR.items()
            ]
        )
        verify_keys(h)
        with self.assertRaises(ValueError):
            verify_keys(pd.concat([h, h]))
