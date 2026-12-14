"""Synthetic recovery, omission, identity and held-measurement checks."""

import unittest

import numpy as np
import pandas as pd

from calibrate import assign, audit, finish
from infer import SEEDS, TISSUES, subtract, token_score
from prepare import HERE, MEASURED, PAIR
from priority import MEASURED_KEYS, aggregate, recovery, results


def toy():
    panel = pd.read_csv(HERE / "panel.csv", dtype=str)
    keys = panel.name + "@" + panel.um
    samples = {}
    refs = {}
    for tissue in TISSUES:
        k = keys[panel.project == tissue].tolist()
        data = pd.DataFrame(np.eye(8), columns=k)
        d = data["genistein@0.05"] * 3 + data["genistein@0.01"]
        a, b = [name + "@" + u for name, u in PAIR[tissue]]
        d = d + data[a] * 2 + data[b]
        ref = {"direct": d, "v17": d}
        if tissue == "basal":
            ref.update({"transcriptome": d, "top100": d})
        samples[tissue] = {p: {s: data.copy() for s in SEEDS} for p in ["a", "b"]}
        refs[tissue] = {p: ref for p in samples[tissue]}
    return samples, refs


class TestControl(unittest.TestCase):
    def test_token_partial_and_duplicate(self):
        row = {"text": "+A +B -C +A -B", "truncated": True}
        v = token_score(row, pd.Index(["A", "B", "C"]))
        np.testing.assert_allclose(v, [(1 + 1 / np.sqrt(3)) / 2, 1 / np.sqrt(2), -1])

    def test_blank_mean(self):
        rows = {"blank1": np.array([1.0, 3.0]), "blank2": np.array([5.0, 3.0])}
        rows.update({str(j): np.array([3.0, 3.0]) for j in range(8)})
        mat, span = subtract(rows, ["A", "B"])
        self.assertEqual(span, 4.0)
        self.assertTrue((mat.values == 0).all())

    def test_unique_and_null(self):
        eye = np.eye(4)
        target = np.arange(4.0)[:, None] + eye
        a = assign(target, eye)[0]
        self.assertEqual(a["exact_fraction"], 1 / 24)
        self.assertTrue(a["passes"])
        self.assertFalse(assign(target, eye[:, ::-1])[0]["passes"])
        tied = assign(target, np.ones_like(eye))[0]
        self.assertEqual(tied["correct"], 0)
        self.assertEqual(tied["exact_fraction"], 1.0)

    def test_ordering_and_omission(self):
        samples, refs = toy()
        rep = recovery(samples)
        self.assertTrue(rep.correct.all())
        raw = aggregate(samples, refs)
        summary, _, flags = results(raw, rep)
        self.assertFalse(summary["rank"].isna().any())
        self.assertTrue(flags.tissue_criteria.all())
        samples["neuron"]["a"][SEEDS[0]].loc[:, "genistein@0.05"] = 0.0
        refs["osteoclast"]["a"]["v17"] = -refs["osteoclast"]["a"]["v17"]
        raw = aggregate(samples, refs)
        _, stable, flags = results(raw, recovery(samples))
        self.assertFalse(
            stable.loc[
                (stable.project == "osteoclast") & (stable.trial == "omit_b"),
                "controls",
            ].item()
        )
        self.assertFalse(
            flags.loc[flags.project == "osteoclast", "tissue_criteria"].item()
        )
        self.assertTrue(flags.loc[flags.project == "basal", "tissue_criteria"].item())

    def test_repeated_exposure_cannot_pass_ties(self):
        samples, _ = toy()
        for by in samples["basal"].values():
            for data in by.values():
                for key in data:
                    if key.startswith("genistein@"):
                        data[key] = data["genistein@0.05"]
        a = recovery(samples)
        x = a.loc[(a.project == "basal") & (a.group == "shared")]
        self.assertEqual(len(x), 24)
        self.assertFalse(x.correct.any())

    def test_synthetic_array(self):
        meta = pd.read_csv(HERE / "design.csv", dtype={"um": str})
        genes = list("ABCD")
        target = pd.DataFrame(np.eye(4), index=genes, columns=MEASURED_KEYS)
        raw = pd.DataFrame(
            {
                x.accession: 2.0 + np.array([u == x.um for u in MEASURED], float)
                for x in meta.itertuples()
            },
            index=genes,
        )
        forecasts = {
            "extended_decoded": target,
            "short_decoded": target.iloc[::-1].set_axis(genes),
        }
        tab, individual = audit(meta, raw, forecasts)
        self.assertEqual(len(tab), 24)
        self.assertEqual(len(individual), 96)
        self.assertEqual(tab.passes.sum(), 21)
        people = pd.DataFrame({"tissue_criteria": [True, False]})
        self.assertEqual(finish(tab, people).qualifies.tolist(), [True, False])
        tab.loc[(tab.comparison == "extended_decoded") & (tab.hour == 24), "passes"] = (
            False
        )
        self.assertFalse(finish(tab, people).qualifies.any())


if __name__ == "__main__":
    unittest.main()
