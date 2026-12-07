"""Compare the prefracture New Mobility Score with the acute mobility checkpoint."""

import argparse
import hashlib
from pathlib import Path

from openpyxl import load_workbook
from target import EXPECTED, HERE, expected_at_capacity, table, trial


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if hashlib.sha256(args.source.read_bytes()).hexdigest() != trial.SHA256:
        raise ValueError("Unexpected source file")
    book = load_workbook(args.source, read_only=True, data_only=True)
    try:
        scores = [
            (r["NMS baseline"], r["CAS Total Follow up"])
            for _, r in trial.participants(book)
        ]
    finally:
        book.close()
    if len(scores) != EXPECTED or any(
        n not in range(10) or cas not in range(7) for n, cas in scores
    ):
        raise ValueError("Incomplete or invalid mobility scores")
    rows = []
    for low in (False, True):
        outcomes = [cas < 6 for n, cas in scores if (n <= 6) == low]
        rows.append([int(low), len(outcomes), sum(outcomes)])
    table(
        HERE / "prefracture_groups.csv",
        ["nms_at_most_six", "assessed", "shortfalls"],
        rows,
        args.write,
    )
    slots = (len(scores) + 2) // 3
    reached, _ = expected_at_capacity([(-n, int(cas < 6)) for n, cas in scores], slots)
    table(
        HERE / "prefracture_review.csv",
        ["eligible", "slots", "expected_documented_reached"],
        [[len(scores), slots, f"{reached:.6f}"]],
        args.write,
    )


if __name__ == "__main__":
    main()
