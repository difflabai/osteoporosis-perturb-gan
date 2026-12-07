"""Rebuild aggregate cells from the original, checksummed participant release."""

import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import xlrd
from clinical_events.evaluate import table

URL = "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0120125.s001&type=supplementary"
SHA = "029d616f3d8c18f5fdb4906230cfd913c9b60c841aedd6dde3457bb9458db106"


def records(raw, write):
    sheet = xlrd.open_workbook(file_contents=raw).sheet_by_name(
        "datasetepidos_v9_sas7b"
    )
    header = sheet.row_values(0)
    ids = set()
    for i in range(1, sheet.nrows):
        r = dict(zip(header, sheet.row_values(i), strict=True))
        identifier = int(r["IDENT"])
        if identifier in ids:
            raise ValueError("Repeated participant")
        ids.add(identifier)
        token = hashlib.sha256(f"epidos-v1/{identifier}".encode()).digest()
        cohort = (
            "evaluation" if int.from_bytes(token, "big") % 3 == 0 else "development"
        )
        density = {1: "higher BMD", 2: "low BMD"}[int(r["DMO_Col"])]
        speed = {1: "slower", 2: "slower", 3: "faster", 4: "faster"}[
            int(r["vit_marche_cl"])
        ]
        age = {1: "under 80", 2: "80 to 84", 3: "85 to 89", 4: "90 or older"}[
            int(r["Age_cl"])
        ]
        event = int(r["Fracture_col"])
        if event not in (0, 1):
            raise ValueError("Invalid fracture status")
        yield cohort, density + " / " + speed, density, density + " / " + age, event


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--source", type=Path, help="Optional local copy of the published supplement"
    )
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if args.source:
        raw = args.source.read_bytes()
    else:
        with urlopen(URL, timeout=45) as stream:
            raw = stream.read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError(
            "Published data differ from the version specified in the analysis"
        )
    cells = Counter()
    for cohort, profile, simple, alternative, event in records(raw, args.write):
        cells[cohort, profile, simple, alternative, event] += 1
    keys = sorted({c[:4] for c in cells})
    data = [
        [*key, cells[key + (1,)], cells[key + (0,)] + cells[key + (1,)]] for key in keys
    ]
    table(
        HERE / "cells.csv",
        ["cohort", "profile", "simple", "alternative", "events", "n"],
        data,
        args.write,
    )
    labels = sorted({key[1] for key in keys if key[0] == "development"})
    dev = []
    for profile in labels:
        matched = [r for r in data if r[0] == "development" and r[1] == profile]
        dev.append([profile, sum(r[4] for r in matched), sum(r[5] for r in matched)])
    table(HERE / "development.csv", ["profile", "events", "n"], dev, args.write)


if __name__ == "__main__":
    main()
