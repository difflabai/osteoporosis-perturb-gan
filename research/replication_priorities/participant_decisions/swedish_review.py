"""Reconstruct referral demand from Lundin et al., table 2."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, table
from regimen_decisions.evaluate import fmt


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    rows = read(HERE / "swedish_gait.csv")
    counts = [int(row["participants"]) for row in rows]
    total = sum(counts)
    cases = sum(n for r, n in zip(rows, counts, strict=True) if r["fracture"] == "yes")
    if (cases, total) != (38, 347):
        raise ValueError("Counts differ from Lundin table 2")
    result = []
    original_capacity = sum(
        n for r, n in zip(rows, counts, strict=True) if r["FRAX"] == "high"
    )
    for model in ("FRAX", "FRAX_with_gait"):
        flagged = [r for r in rows if r[model] == "high"]
        referrals = sum(int(r["participants"]) for r in flagged)
        hits = sum(int(r["participants"]) for r in flagged if r["fracture"] == "yes")
        # At the original capacity the published categories leave within-band order unknown.
        # Uniform selection is an explicit decision rule with a calculable expectation.
        tied_hits = original_capacity * hits / referrals
        result.append(
            [
                model,
                referrals,
                hits,
                referrals - hits,
                fmt(hits / cases),
                fmt(hits / referrals),
                original_capacity,
                fmt(tied_hits),
                max(0, original_capacity - (referrals - hits)),
                min(original_capacity, hits),
            ]
        )
    table(
        HERE / "swedish_review.csv",
        [
            "rule",
            "people_flagged",
            "fracture_cases_flagged",
            "noncases_flagged",
            "sensitivity",
            "positive_predictive_value",
            "matched_capacity",
            "expected_cases_uniform_ties",
            "min_cases_at_capacity",
            "max_cases_at_capacity",
        ],
        result,
        write,
    )


if __name__ == "__main__":
    main()
