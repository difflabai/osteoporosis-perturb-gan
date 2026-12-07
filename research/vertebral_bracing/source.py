"""Check the six-month source margins without using the 48-week cohort."""

import argparse
import csv
import json
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
PUBMED = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id=27344644"


def tables(target, tolerance=0.5):
    """Counts feasible within tolerance (tenths of one percentage point)."""
    sensitivity, specificity, ppv = target

    def agrees(num, den, level):
        return (
            den and (level - tolerance) * den <= 1000 * num < (level + tolerance) * den
        )

    found = []
    for cases in range(1, 153):
        for tp in range(1, cases + 1):
            if not agrees(tp, cases, sensitivity):
                continue
            for healthy in range(1, 154 - cases):
                for fp in range(healthy + 1):
                    if agrees(tp, tp + fp, ppv) and agrees(
                        healthy - fp, healthy, specificity
                    ):
                        found.append(
                            {"tp": tp, "fp": fp, "fn": cases - tp, "tn": healthy - fp}
                        )
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.fetch:
        with urlopen(PUBMED, timeout=30) as stream:
            abstract = " ".join("".join(ET.parse(stream).getroot().itertext()).split())
        for words in [
            "153 patients completed",
            "53.3, 87.8, and 51.6",
            "65.5, 84.8, and 51.4",
        ]:
            assert words in abstract, words
    baseline, month = [tables(x) for x in [(533, 878, 516), (655, 848, 514)]]
    [row] = baseline
    assert not month
    with (ROOT / "development.csv").open() as stream:
        source = list(csv.DictReader(stream))
    assert [(r["group"], int(r["total"]), int(r["nonunion"])) for r in source] == [
        ("fluid", row["tp"] + row["fp"], row["tp"]),
        ("other", row["fn"] + row["tn"], row["fn"]),
    ]
    print(
        json.dumps(
            {
                "baseline": baseline,
                "month": month,
                "month_within_0.1pp": tables((655, 848, 514), 1),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
