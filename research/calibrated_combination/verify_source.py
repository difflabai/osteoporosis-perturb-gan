"""Check the four encoded WHI groups against the archived primary paper's JATS XML."""

import argparse
import csv
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(tree, table):
    return [
        ["".join(cell.itertext()).strip() for cell in row]
        for row in tree.findall(f".//table-wrap[@id='{table}']//tr")
    ]


def verify(path):
    tree = ET.parse(path)
    baseline = rows(tree, "T1")
    expected_order = ["Active CaD/", "Active CaD/", "Placebo CaD/", "Placebo CaD/"]
    if (
        baseline[2][1:5] != expected_order
        or baseline[3][1:5] != ["Active HT", "Placebo HT"] * 2
    ):
        raise ValueError("Unexpected WHI table columns")
    ages = [r for r in baseline if r[0] in {"50–59", "60–69", "70–79"}]
    if len(ages) != 3:
        raise ValueError("Incomplete age denominators")
    totals = [sum(int(r[i]) for r in ages) for i in [1, 3, 5, 7]]
    source = rows(tree, "T2")
    if source[1][:3] != ["", "Active", "Placebo"]:
        raise ValueError("Unexpected event groups")
    counts = [
        int(r[i]) for r in source if r[0] in {"Active", "Placebo"} for i in [1, 3]
    ]
    if len(counts) != 4 or sum(totals) != 16089:
        raise ValueError("Incomplete WHI results")
    for arm, n, x in zip(["both", "second", "first", "neither"], totals, counts):
        with (ROOT / "whi" / f"{arm}.csv").open() as stream:
            table = {
                (r["first"], r["second"]): int(r["people"])
                for r in csv.DictReader(stream)
            }
        if table != {
            ("no", "no"): n - x,
            ("no", "yes"): 0,
            ("yes", "no"): 0,
            ("yes", "yes"): x,
        }:
            raise ValueError(f"WHI count mismatch in {arm}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("article_xml", type=Path)
    verify(cli.parse_args().article_xml)
    print("Verified WHI source denominators and fracture events")
