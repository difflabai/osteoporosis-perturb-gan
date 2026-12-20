"""Check folds, training-only ranks, negative controls and ties independently."""

import sys
import unittest
from dataclasses import replace
from unittest.mock import patch

import numpy as np
import pandas as pd

with patch.object(sys, "path", list(sys.path)):
    import text_eval as t
    from text_eval import bt, ev, m, prev, r


def synthetic(seed=19):
    rng = np.random.default_rng(seed)
    family = np.repeat(np.arange(24), 2)
    n = len(family)
    x = rng.normal(size=(n, 16))
    kernels = {}
    for j in (1, 4, 5, 9, 11, 13, 15):
        z = rng.normal(size=(n, 7))
        z = z / np.linalg.norm(z, axis=1, keepdims=True)
        kernels[j] = z @ z.T
    study = m.Study(family, family % 4, family.copy(), x, kernels, np.ones((n, 4)))
    study.validate()
    y = rng.integers(0, 2, n)
    return study, y, rng.normal(size=(n, 17)), rng.normal(size=(n, 20))


class SeparateInputs(unittest.TestCase):
    def test_controls_use_only_their_columns(self):
        a, y, d, prefix = synthetic()
        tr, te = a.split(3, 1.0)
        corrupted = a.static.copy()
        corrupted[:, 8:] *= -11
        b = replace(
            a,
            static=corrupted,
            kernels={k: (v if k < 8 else np.eye(len(v))) for k, v in a.kernels.items()},
        )
        for arm in ["prefix", "cheap"]:
            x, z = bt.features(a, tr, y[tr], te, arm, d, prefix)
            v, w = bt.features(
                b,
                tr,
                y[tr],
                te,
                arm,
                d if arm == "cheap" else None,
                prefix if arm == "prefix" else None,
            )
            for q, h in [(x, v), (z, w)]:
                np.testing.assert_array_equal(q, h)
                np.testing.assert_array_equal(q[:, 8:], np.tile(q[:, 8:10], 4))
        for arm in ["lengths", "kernel"]:
            x, z = bt.features(a, tr, y[tr], te, arm, None, None)
            v, w = a.data(tr, y[tr], te)
            masked = np.arange(9 if arm == "lengths" else 8, 16, 2)
            other = np.setdiff1d(np.arange(16), masked)
            for q, h in [(x, v), (z, w)]:
                np.testing.assert_array_equal(q[:, masked], 0)
                np.testing.assert_array_equal(q[:, other], h[:, other])
        x, z = bt.features(a, tr, y[tr], te, "reference", None, None)
        for q, h in [(x, v), (z, w)]:
            np.testing.assert_array_equal(q[:, 8:], np.tile(h[:, 8:10], 4))

    def test_training_rows_are_unchanged_by_held_drugs(self):
        a, y, d, p = synthetic(41)
        tr, te = a.split(2, 1.0)
        static = a.static.copy()
        static[te] *= -1500
        matrices = {k: v.copy() for k, v in a.kernels.items()}
        for z in matrices.values():
            z[te, :] *= -1.0
            z[:, te] *= -1.0
        b = replace(a, static=static, kernels=matrices)
        e = d.copy()
        e[te] *= 10.0
        h = p.copy()
        h[te] += 200.0
        y2 = y.copy()
        y2[te] = 1 - y2[te]
        for arm in bt.ARMS:
            x, test = bt.features(a, tr, y[tr], te, arm, d, p)
            v, new = bt.features(b, tr, y2[tr], te, arm, e, h)
            np.testing.assert_array_equal(x, v)
            self.assertGreater(np.max(abs(test - new)), 0.1)
            _, same = bt.features(a, tr, y2[tr], te, arm, d, p)
            np.testing.assert_array_equal(test, same)
        with self.assertRaisesRegex(ValueError, "overlap"):
            bt.pair(d, a, tr, y[tr], tr[:1], "cheap")

    def test_mask_reduced_models_before_ranking(self):
        a, y, _, _ = synthetic()
        tr, te = a.split(1, 1.0)
        v, w = a.data(tr, y[tr], te)
        for n in r.ARMS.values():
            x, z = r.reduce(v, w, n)
            for i, j in [(v, x), (w, z)]:
                np.testing.assert_array_equal(j[:, n:], 0)
                np.testing.assert_array_equal(j[:, :n], i[:, :n])
        with self.assertRaises(ValueError):
            r.reduce(v, w, 15)

    def test_family_assignments_do_not_see_labels(self):
        a, y, _, _ = synthetic()
        panel = pd.DataFrame({"family": a.family, "flag": y})
        for run in r.RUNS:
            fold = r.assign(panel, run)
            np.testing.assert_array_equal(fold, r.assign(panel.assign(flag=1 - y), run))
            self.assertTrue((fold[::2] == fold[1::2]).all())
            self.assertEqual(len(np.unique(fold)), 4)


class PairChecks(unittest.TestCase):
    def test_resampling_matches_repeated_family_rows(self):
        family = np.array([0, 0, 1, 2, 3, 4])
        y = np.array([1, 0, 0, 1, 1, 0])
        x = np.column_stack([[8, 6, 8, 3, 2, 1], [2, 6, 1, 4, 2, 2]])
        group = np.array([0, 0, 0, 0, 1, 1])
        i, j = m.pairs(group, family, y)
        self.assertEqual(list(zip(i, j, strict=True)), [(0, 2), (3, 1), (3, 2), (4, 5)])
        a = ev.orientation(x, i, j)
        self.assertEqual(a[0, 0], 0.5)
        w = prev.weights(family, 30)
        np.testing.assert_array_equal(w[:, 0], w[:, 1])
        dist = prev.bootstrap(w, i, j, a)
        for v, row in zip(w, dist, strict=True):
            idx = np.repeat(np.arange(len(y)), v)
            left, right = m.pairs(group[idx], family[idx], y[idx])
            if len(left):
                np.testing.assert_allclose(
                    row, ev.orientation(x[idx], left, right).mean(0)
                )
            else:
                self.assertTrue(np.isnan(row).all())
        np.testing.assert_array_equal(ev.orientation(-x, i, j), 1 - a)

    def test_missing_pairs_remain_missing(self):
        _, y, _, _ = synthetic()
        family = np.arange(len(y))
        x = np.zeros((len(y), len(t.KEYS)))
        z = ev.top(pd.DataFrame({"fold": family % 4}), x, m.N)
        w = prev.weights(family, 10)
        one = (1, family % 4, x, z)
        a, b = t.summarize("empty", [one], w, family, y, y == 1)
        self.assertTrue(all(v["pairs"] == 0 and np.isnan(v["right"]) for v in a))
        self.assertTrue(all(v["runs"] == 0 and "mean" not in v for v in b))
        q, h = t.summarize("full", [one], w, family, y, np.ones(len(y), bool))
        self.assertTrue(all(v["ties"] == v["pairs"] and v["right"] == 0.5 for v in q))
        self.assertTrue(all(v["mean"] == 0.5 and v["choices"] == 20 for v in h))

    def test_require_every_condition(self):
        row = {
            "mean": 0.6,
            "wins": 9,
            "gap_low": 1e-7,
            "mean_found": 4,
            "main_other_found": 4,
        }
        self.assertTrue(prev.decision(row))
        for k, v in [("mean", 0.599), ("wins", 8), ("gap_low", 0), ("mean_found", 3)]:
            self.assertFalse(prev.decision({**row, k: v}))


if __name__ == "__main__":
    unittest.main()
