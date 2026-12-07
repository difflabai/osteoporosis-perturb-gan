"""Compare expected case capture at equal capacity under uniform tie-breaking."""

import argparse
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read, table
from regimen_decisions.evaluate import fmt


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    write = cli.parse_args().write
    methods = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for r in read(HERE / "predictions.csv"):
        # Identical model probabilities define exchangeable priority within that score.
        group = methods[r["method"]][float(r["forecast"])]
        group[0] += int(r["events"])
        group[1] += int(r["n"])
    out = []
    for name, groups in methods.items():
        events = sum(v[0] for v in groups.values())
        capacity = sum(v[1] for v in groups.values()) // 5
        left = capacity
        selected = Fraction(0)
        for _, (e, n) in sorted(groups.items(), reverse=True):
            take = min(left, n)
            selected += Fraction(take * e, n)
            left -= take
            if not left:
                break
        out.append(
            [
                name,
                capacity,
                events,
                fmt(float(selected)),
                fmt(float(selected / capacity)),
                fmt(float(selected / events)),
            ]
        )
    table(
        HERE / "referrals.csv",
        [
            "method",
            "capacity",
            "observed_cases",
            "expected_cases_captured",
            "expected_referral_yield",
            "expected_share_captured",
        ],
        out,
        write,
    )


if __name__ == "__main__":
    main()
