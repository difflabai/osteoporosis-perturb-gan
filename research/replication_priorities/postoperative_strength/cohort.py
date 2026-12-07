"""Reconstruct the randomized functional outcome cells from the published workbook."""

import argparse
import hashlib
import io
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clinical_events.evaluate import table

URL = "https://journals.plos.org/plosone/article/file?type=supplementary&id=10.1371/journal.pone.0179867.s002"
SHA256 = "a0522186ddcc546cbb18c092939325162621858d554657641bda41a014f3d32c"


def participants(book):
    sheet = iter(book["Ark1"].values)
    header = next(row for row in sheet if row[0] == "Group")
    for number, values in enumerate(sheet, 27):
        row = dict(zip(header, values, strict=True))
        yield number, row


def records(book):
    for number, row in participants(book):
        arm = {1: "control", 2: "active"}[row["Group"]]
        priority = {0: 0, 1: 1}[row["Fracture type"]]
        response = {0: 0, 1: 1, None: None}[row["Independent mobility"]]
        baseline = row["Max MVT F baseline (N)"] / row["Max MVT NF baseline (N)"]
        injured, other = row["Max MVT F Follow-up (N)"], row["Max MVT NF Follow-up (N)"]
        change = (
            None
            if injured is None or other is None
            else 100 * (injured / other - baseline)
        )
        yield (
            str(number),
            arm,
            priority,
            response,
            {"injured to contralateral force ratio change in points": change},
        )


def mobility_timing(book, write):
    """Post hoc cumulative incidence of documented independence during admission."""
    by_arm = defaultdict(list)
    for _, row in participants(book):
        day = row["Day of independent mobility"]
        if (day is not None) != bool(row["Independent mobility"]):
            raise ValueError("Independence flag and event day disagree")
        arm = {1: "control", 2: "active"}[row["Group"]]
        by_arm[arm].append(day)
    last_day = max(day for days in by_arm.values() for day in days if day is not None)
    daily = []
    for stop in range(1, last_day + 1):
        counts = [
            sum(day is not None and day <= stop for day in by_arm[arm])
            for arm in ("active", "control")
        ]
        daily.append(
            [stop, counts[0], len(by_arm["active"]), counts[1], len(by_arm["control"])]
        )
    table(
        HERE / "mobility_timing.csv",
        [
            "postoperative_day",
            "active_independent",
            "active_randomized",
            "control_independent",
            "control_randomized",
        ],
        daily,
        write,
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, help="Local copy of the original workbook")
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.source:
        raw = args.source.read_bytes()
    else:
        with urlopen(URL, timeout=45) as stream:
            raw = stream.read()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError("Source workbook digest differs")
    with io.BytesIO(raw) as source:
        book = load_workbook(source, read_only=True, data_only=True)
        observations = list(records(book))
        mobility_timing(book, args.write)
        book.close()
    if len({row[0] for row in observations}) != len(observations):
        raise ValueError("Duplicate participant")
    groups = defaultdict(list)
    for identifier, arm, priority, response, changes in observations:
        digest = hashlib.sha256(("rehab-capacity-v1|" + identifier).encode()).digest()
        groups[arm, priority].append((digest, response, changes))
    cells = []
    measures = []
    for (arm, priority), members in sorted(groups.items()):
        ordered = sorted(members, key=lambda r: r[0])
        for fold in (0, 1):
            sample = ordered[fold::2]
            cells.append(
                [
                    fold,
                    arm,
                    priority,
                    len(sample),
                    sum(r[1] is not None for r in sample),
                    sum(r[1] == 1 for r in sample),
                ]
            )
        for outcome in members[0][2]:
            values = [r[2][outcome] for r in members if r[2][outcome] is not None]
            measures.append(
                [
                    arm,
                    priority,
                    outcome,
                    len(values),
                    f"{mean(values):.8f}" if values else "",
                ]
            )
    table(
        HERE / "cells.csv",
        ["fold", "arm", "priority", "n", "assessed", "events"],
        cells,
        args.write,
    )
    table(
        HERE / "secondary.csv",
        ["arm", "priority", "measure", "assessed", "mean_change"],
        measures,
        args.write,
    )
    for fold in (0, 1):
        folder = HERE / f"fold{fold}"
        if args.write:
            folder.mkdir(exist_ok=True)
        train = [
            [f"{arm}_{priority}", n, e]
            for f, arm, priority, n, observed, e in cells
            if f == fold
        ]
        table(folder / "development.csv", ["profile", "n", "events"], train, args.write)


if __name__ == "__main__":
    main()
