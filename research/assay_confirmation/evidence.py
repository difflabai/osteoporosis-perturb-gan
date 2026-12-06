"""Extract four matched placebo and romosozumab contrasts from the FRAME biopsy tables."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent


def extract(xml):
    wanted = {"Table 3": {"Cn‐MS/BS", "Ec‐MS/BS"}, "Table 4": {"Cn‐ES/BS", "Ec‐ES/BS"}}
    output = []
    for table in ET.fromstring(xml).findall(".//table-wrap"):
        label = table.findtext("label")
        if label not in wanted:
            continue
        for row in table.findall(".//tr"):
            cells = ["".join(cell.itertext()).strip() for cell in row]
            if cells[0] not in wanted[label]:
                continue
            for month, offset in [(2, 1), (12, 4)]:
                placebo, active, p = cells[offset : offset + 3]
                output.append([label, cells[0], month, placebo, active, p])
    if len(output) != 8:
        raise ValueError("Missing FRAME study contrasts")
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "table",
            "endpoint",
            "month",
            "placebo_median_pct",
            "active_median_pct",
            "published_p",
        ]
    )
    writer.writerows(output)
    return stream.getvalue()


def run(check_sources):
    spec = json.loads((ROOT / "evidence_source.json").read_text())
    source = ROOT / "biopsy_tables.csv"
    if check_sources:
        with urlopen(spec["url"], timeout=30) as response:
            xml = response.read()
        if (
            hashlib.sha256(xml).hexdigest() != spec["sha256"]
            or extract(xml) != source.read_text()
        ):
            raise ValueError("FRAME source or extraction differs")
    with source.open() as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        row["difference_of_medians_pp"] = (
            f"{float(row['active_median_pct']) - float(row['placebo_median_pct']):.1f}"
        )
    with (ROOT / "functional_context.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    run(parser.parse_args().check_sources)
