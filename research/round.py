"""Replay the six-versus-six comparison against the frozen full-response gate."""

import csv

AS_OF = "24 December 2026"
PROJECT = "osteoporosis-perturb-gan"
NAME = "Osteoporosis"
COUNT = "2,265"
COUNT_LABEL = "distinct drug structures screened"
POOL = "12 US-listed drugs with full model confirmation"
ENDPOINT = "Pass the full predicted-RNA confirmation rule in all four settings"
LEGACY_REPORT = ""
EVALUATION = "Replay of the frozen six-versus-six comparison on longer model responses."
SOURCE = "results/catalog_screen/confirmation_ranking.csv"


def evaluate(root):
    with (root / SOURCE).open(newline="") as f:
        rows = list(csv.DictReader(f))
    picks = {
        method: [r["id"] for r in rows if r["group"] == group]
        for method, group in [
            ("Catalogue leaders", "lead"),
            ("Score-independent controls", "comparison"),
        ]
    }
    flags = {"True": True, "False": False}
    outcomes = {r["id"]: flags[r["qualifies"]] for r in rows}
    return picks, outcomes
