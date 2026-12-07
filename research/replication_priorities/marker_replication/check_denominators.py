"""Verify the FLEX imaging denominators against the published rounded risks."""

import sys
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import read


def main():
    for r in read(HERE / "flex_imaging.csv"):
        events = int(r["events"])
        pct = Decimal(r["published_pct"])
        sources = {
            s["arm"]: s for s in read(HERE / r["source_folder"] / "development.csv")
        }
        source = sources[r["arm"]]
        tolerance = Decimal("0.05")
        candidates = [
            n
            for n in range(events, int(r["maximum_n"]) + 1)
            if (pct - tolerance) * n <= 100 * events < (pct + tolerance) * n
        ]
        if candidates != [int(source["total"])] or events != int(source["events"]):
            raise ValueError(
                f"Published proportion does not identify the source arm: {r}"
            )


if __name__ == "__main__":
    main()
