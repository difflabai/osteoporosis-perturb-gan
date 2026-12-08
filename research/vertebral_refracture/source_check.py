"""Compare both Italian reports' group means with the released workbook."""

import argparse
import hashlib
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

import pandas as pd
from cohort import cohort, table

SOURCES = [
    (
        "previous_fracture",
        "PMC7870050",
        "pone.0245967.t002",
        {0: 1, 1: 3},
        "6b32f0a8d2e20010cdc4842b0a55d92defaa23eaf17033a96092a270455c86fe",
    ),
    (
        "no_previous_fracture",
        "PMC8523735",
        "Tab1",
        {1: 4, 0: 6},
        "74f7c8290722b12f40e19fa1ff85827bbd27cb40d2a5e15b1139e646968a9300",
    ),
]
LABELS = {
    "Menopause age": "menopause_age",
    "Weight": "weight",
    "Age": "Age",
    "BMI": "BMI",
    "Lumbar BMC": "LBMC",
    "Lumbar BMD": "LBMD",
    "Lumbar BSI": "LBSI",
    "Neck BMC": "Neck_BMC",
    "Neck BMD": "Neck_BMD",
    "Neck BSI": "Neck_BSI",
    "Total Femur BMC": "FTot_BMC",
    "Total Femur BMD": "FTot_BMD",
    "Total Femur BSI": "Ftot_BSI",
    "TF BMC": "FTot_BMC",
    "TF BMD": "FTot_BMD",
    "TF BSI": "Ftot_BSI",
}


def compare(cache, write):
    d = pd.concat([cohort(cache, part, True) for part in ("development", "reserved")])
    means = d.groupby("event").mean()
    rows = []
    for paper, pmc, key, positions, digest in SOURCES:
        path = cache / f"{pmc}.xml"
        if path.exists():
            payload = path.read_bytes()
        else:
            url = f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml"
            with urlopen(url, timeout=30) as r:
                payload = r.read()
        if hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError(f"Source XML changed: {pmc}")
        if not path.exists():
            path.write_bytes(payload)
        root = ET.fromstring(payload)
        tab = root.find(f".//table-wrap[@id='{key}']")
        for tr in tab.findall(".//tr"):
            fields = [" ".join("".join(c.itertext()).split()) for c in tr]
            if not fields or fields[0] not in LABELS:
                continue
            col = LABELS[fields[0]]
            for event, i in positions.items():
                value = Decimal(fields[i])
                actual = means.loc[event, col]
                half_unit = 0.5 * 10.0 ** value.as_tuple().exponent
                rows.append(
                    [
                        paper,
                        col,
                        event,
                        float(value),
                        actual,
                        abs(float(value) - actual) <= half_unit + 1e-12,
                    ]
                )
    result = pd.DataFrame(
        rows,
        columns=[
            "publication",
            "variable",
            "event",
            "published_mean",
            "workbook_mean",
            "matches_printed_precision",
        ],
    )
    assert result.groupby("publication").size().to_dict() == {
        "no_previous_fracture": 26,
        "previous_fracture": 24,
    }
    table(result, "source_means.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    compare(args.cache, args.write)
