"""Check control-only inputs, equal slots and paired comparisons on invented grades."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from iteration_scope import local_imports

with local_imports():
    import control_evaluate as ev
    from control_evaluate import NO, OPEN, PG, YES, rank
fit = rank.fit


def fake(n=12):
    v = np.arange(n)
    a = pd.DataFrame(
        {
            "key": [f"k{i:03}" for i in v],
            "sid": v,
            "fold": v % 4,
            "family": v + 100,
            "order": v // 4 + 1,
        }
    )
    for j, name in enumerate(["Requirement 624132 ", fit.COMP, fit.HEALTH]):
        for k, m in enumerate(fit.FIELDS):
            a[name + m] = (v + k + 3 * j) % 7 / 6.0
    return a


def sample(n=12):
    a = fake(n)
    a["id"] = a.key
    a["group"] = "reserved"
    a["panel"] = "reserved"
    a["job"] = "all"
    a["revised"] = np.where(a.sid < 3, YES, NO)
    for m in rank.methods("all"):
        a[m] = -a.sid
    a[PG] = a.sid
    for name in ev.CHECKS:
        a[name] = a.sid >= 7
    a["unresolved"] = a.sid.isin([0, 2, 6])
    a["result"] = np.where(a.complete, YES, np.where(a.unresolved, OPEN, NO))
    return a


class Features(unittest.TestCase):
    def test_no_target(self):
        a = fake()
        x = fit.control_inputs(a)
        for m in fit.FIELDS:
            a["Requirement 624132 " + m] = np.nan
        np.testing.assert_array_equal(x, fit.control_inputs(a))
        np.testing.assert_array_equal(x[:, :5] * x[:, 5:10], x[:, 10:15])
        np.testing.assert_allclose(x[:, :5].mean(1) * x[:, 5:10].mean(1), x[:, -1])
        a.loc[2, fit.COMP + fit.FIELDS[-1]] = 1.1
        with self.assertRaises(ValueError):
            fit.control_inputs(a)

    def test_target_grades_are_unused(self):
        t = fake(32)
        tr, te = fit.groups(t, None, "0", 1)
        q = t.assign(training=t.fold.ne(0))
        flags = np.random.default_rng(11).integers(0, 2, (len(tr), 5)).astype(bool)
        with (
            patch.object(fit.bank, "read", return_value=q),
            patch.object(fit.bank, "verify_rows"),
            patch.object(fit.bank, "targets", return_value=flags) as grades,
        ):
            for job in ["all", "shuffled"]:
                args, z, b = fit.inputs(t, None, "0", job)
                if job == "all":
                    np.testing.assert_array_equal(args[-1], flags[:, 2] & flags[:, 3])
                flags[:, [0, 1, 4]] ^= True
                again, zz, bb = fit.inputs(t, None, "0", job)
                for x, y in zip(args, again, strict=True):
                    np.testing.assert_array_equal(x, y)
                np.testing.assert_array_equal(grades.call_args[0][1], tr)
                np.testing.assert_array_equal(b.sid, te)
                np.testing.assert_array_equal(z, zz)
                self.assertTrue(bb.equals(b))

    def test_ordered_budgets_and_family_guard(self):
        t = fake(32)
        tr, te = fit.groups(t, None, "1", 0.25)
        self.assertEqual(len(tr), 6)
        self.assertEqual(len(te), 8)
        t.loc[te[0], "family"] = t.loc[tr[0], "family"]
        with self.assertRaises(ValueError):
            fit.groups(t, None, "1", 1)
        with self.assertRaises(ValueError):
            fit.groups(t, None, "9", 1)

    def test_shuffle_preserves_control_pairs_in_each_group(self):
        q = np.arange(60).reshape(20, 3)
        g = np.arange(20) % 3
        r = fit.data.scramble(g, q, 3)
        self.assertFalse(np.array_equal(q, r))
        for i in np.unique(g):
            self.assertEqual(sorted(q[g == i].tolist()), sorted(r[g == i].tolist()))


class Orders(unittest.TestCase):
    def test_ranking_guard(self):
        a = sample().iloc[::-1].copy()
        a[PG] = 1.0
        self.assertEqual(rank.rank(a, PG).sid.tolist(), list(range(len(a))))
        with self.assertRaises(ValueError):
            rank.rank(pd.concat([a, a]), PG)
        a.iloc[0, a.columns.get_loc(PG)] = np.nan
        with self.assertRaises(ValueError):
            rank.rank(a, PG)

    def test_equal_slots(self):
        a = sample()
        w = rank.choices(a)
        self.assertEqual(rank.picks(w, "reserved")[PG], a.key.tolist()[::-1][:5])
        with self.assertRaises(ValueError):
            rank.picks(w.iloc[1:], "reserved")
        with self.assertRaises(ValueError):
            rank.choices(a.iloc[:4])

    def test_missing_cannot_count_twice(self):
        a = sample()
        with patch.object(ev, "BOOT", 100):
            rows, groups, _ = ev.results(a, "reserved", "all", "any")
        s = pd.DataFrame(rows).set_index("method")
        self.assertEqual(len(groups), len(rows))
        self.assertEqual(s.loc[PG, "gain"], 0)
        self.assertEqual(
            s.loc[rank.PAST, ["gain", "worst", "best"]].tolist(), [5, 3, 5]
        )
        self.assertEqual(s.loc[PG, ["lo", "hi"]].tolist(), [0.0, 0.0])
        self.assertEqual(s.loc[PG, "resamples"], 100)

    def test_short_list(self):
        a = sample()
        rows, _, _ = ev.results(a, "reserved", "all", "first")
        self.assertTrue(
            all(
                m["picks"] == 3 and m["resamples"] == 0 and np.isnan(m["lo"])
                for m in rows
            )
        )

    def test_paired_rerank(self):
        a = sample()
        a["family"] = a.sid // 2
        orders = ev.indices(a, [PG, rank.PAST, PG])
        with patch.object(ev, "BOOT", 81):
            limits, total = ev.paired(a, orders)
        counts, idx = ev.fm.resamples(a, "family", False, 81, ev.SEED)
        hits = np.array(
            [
                [
                    sum(np.repeat(a.complete.to_numpy()[r], c[idx[r]])[:5])
                    for r in orders[0][1].T
                ]
                for c in counts
            ]
        )
        self.assertEqual(total, 81)
        np.testing.assert_allclose(
            limits, np.quantile(hits[:, :1] - hits, [0.025, 0.975], axis=0)
        )

    def test_cluster_must_stay_together(self):
        a = sample()
        a["group"] = a.fold
        a.loc[1, "family"] = a.family.iloc[0]
        with self.assertRaises(ValueError):
            ev.fm.resamples(a, "family", True, 20, 11)


if __name__ == "__main__":
    unittest.main()
