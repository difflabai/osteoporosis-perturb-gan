"""Review boundaries and the published counts."""

import unittest

from guide import guide
from inventory import HOME, match, rows
from trials import check_pair, checked_review, coverage, summarize, unique


class TrialTests(unittest.TestCase):
    def test_words_and_other_names(self):
        words = {"a": {"melatonin"}, "b": {"ab"}, "c": {"foo bar"}}
        self.assertEqual(
            list(match([{"name": "melatonins", "type": "DRUG"}], words)), []
        )
        self.assertEqual(
            list(match([{"name": "melatonin", "type": "DEVICE"}], words)), []
        )
        self.assertEqual(
            list(
                match(
                    [
                        {
                            "name": "ab",
                            "type": "DRUG",
                            "otherNames": ["foo", "bar", "Melatonin 1"],
                        }
                    ],
                    words,
                )
            ),
            [("a", "alias", "melatonin")],
        )
        self.assertEqual(
            list(
                match(
                    [{"name": "foo-bar (additional ingredients)", "type": "DRUG"}],
                    words,
                )
            ),
            [("c", "name", "foo bar")],
        )

    def test_no_repeated_link(self):
        with self.assertRaises(ValueError):
            unique([{"k": "x"}, {"k": "x"}], ["k"])

    def test_both_groups_same_measure(self):
        link = {
            "design": "add-on",
            "population": "A",
            "question": "score",
            "trial": "n",
            "name": "x",
            "with_group": "T",
            "comparison_group": "P",
            "outcome": "2",
        }
        row = {
            "group": "T",
            "outcome": "2",
            "section": "1",
            "category": "1",
            "time": "week 4",
            "value": "0",
            "section_n": "1 Participants",
            "outcome_n": "9 Participants",
        }
        second = {**row, "group": "P"}
        check_pair(link, [row, second])
        for patch in [
            {"section": "2"},
            {"category": "2"},
            {"outcome": "3"},
            {"value": "NA"},
            {"value": ""},
            {"value": "NaN"},
            {"time": "at baseline"},
            {"section_n": "0 Participants"},
            {"group": "T"},
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                check_pair(link, [row, {**second, **patch}])
        for patch in [
            {"with_group": "P"},
            {"design": "pooled"},
            {"design": "shared"},
            {"design": "alternative"},
        ]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                check_pair({**link, **patch}, [row, second])

    def test_review_totals(self):
        _, panel, links, by_key = checked_review()
        self.assertEqual(len(panel), 329)
        self.assertEqual(len(links), 11)
        self.assertEqual(len(by_key), 8)
        self.assertEqual(
            sum(int(r["condition_search"]) for r in rows(HOME / "search.csv")), 202
        )
        self.assertEqual(sum(int(r["primary"]) for r in rows(HOME / "records.csv")), 17)
        self.assertEqual(len({r["trial"] for r in links}), 11)
        self.assertEqual(len({r["trial"] for r in links if r["focus"] == "1"}), 7)
        judged = [r for r in links if r["counted"]]
        self.assertEqual(len(judged), 5)
        self.assertEqual(len({r["trial"] for r in judged}), 5)
        self.assertEqual(sum(r["design"] == "add-on" for r in judged), 2)
        self.assertEqual(sum(r["earlier"] == "0" for r in judged), 4)
        still_open = [r for r in judged if r["lab"] == "Too little data"]
        self.assertEqual(len({r["key"] for r in still_open}), 3)
        self.assertEqual(
            len({r["key"] for r in still_open if r["first_link"] == "1"}), 2
        )
        check = {r["method"]: r for r in coverage(panel, summarize(panel, by_key))}
        self.assertEqual(len(check), 35)
        self.assertEqual(check["Full medicine list"]["comparison"], 4)
        self.assertEqual(check["All distinct picks"]["medicines"], 91)
        self.assertEqual(check["All distinct picks"]["comparison"], 0)
        self.assertEqual(check["ParticleGAN"]["comparison"], 0)
        self.assertEqual(check["ParticleGAN repeat"]["comparison"], 0)
        self.assertEqual(check["CellGemma drug"]["comparison"], 0)
        self.assertEqual(check["Fingerprint"]["comparison"], 0)
        self.assertEqual((HOME / "GUIDE.md").read_bytes(), guide())

    def test_endpoint_specific_denominator(self):
        measures = rows(HOME / "measures.csv")
        spine = [
            r
            for r in measures
            if r["trial"] == "NCT00355342" and r["section_label"] == "Week 156"
        ]
        self.assertEqual(
            [r["section_n"] for r in spine], ["51 Participants", "57 Participants"]
        )
        hip = [r for r in measures if r["trial"] == "NCT01690000"]
        self.assertEqual([r["value"] for r in hip], ["-0.05", "-1.45"])
        self.assertEqual(
            [r["outcome_n"] for r in hip], ["39 Participants", "37 Participants"]
        )
        self.assertEqual({r["spread_type"] for r in hip}, {"Standard Error"})


if __name__ == "__main__":
    unittest.main()
