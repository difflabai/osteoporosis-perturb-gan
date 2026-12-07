"""Extract scored measures only; keep the original author workbook untouched."""

import argparse
import csv
import hashlib
from io import BytesIO, StringIO
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from openpyxl import load_workbook

from data import ARMS, PATIENTS

URL = "https://aperta.ulakbim.gov.tr/api/records/274295/files/DRF%20DATA.xlsx/content"
DIGEST = "a4abca04e9c10b1b80c18907d9ff709a6ce66819334365d9ebe9965fcf434aae"
SHEETS = ("Conventional Physiotherapy", "Closed Kinetic Chain Exercise")
COLS = {
    "yaş": "age",
    "kırık gerçekleşme süresi GÜN": "reported_days",
    "VAShrktB": "pain_before",
    "VAShrktA": "pain_after",
    "ekstB": "extension_before",
    "ekstA": "extension_after",
    "flexB": "flexion_before",
    "flexA": "flexion_after",
    "DASHB": "dash_before",
    "DASHA": "dash_after",
    "JpsB": "position_before",
    "JpsA": "position_after",
}


def extract(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("The trial workbook changed")
    book = load_workbook(BytesIO(raw), read_only=True, data_only=True)
    if tuple(book.sheetnames) != SHEETS:
        raise ValueError("Unexpected treatment arms")
    stream = StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["record", "arm", "fold", *COLS.values()])
    rng = np.random.default_rng(71201)
    for arm, sheet in enumerate(book.worksheets):
        values = list(sheet.values)
        if len(values) != 21 or [r[0] for r in values[1:]] != list(range(1, 21)):
            raise ValueError("Unexpected row identifiers")
        headers = list(values[0])
        indices = [headers.index(k) for k in COLS]
        fold = np.empty(20, dtype=int)
        fold[rng.permutation(20)] = np.arange(20) % 5
        for i, r in enumerate(values[1:]):
            numbers = [r[j] for j in indices]
            if not all(isinstance(v, (int, float)) and np.isfinite(v) for v in numbers):
                raise ValueError("Missing or invalid measurement")
            writer.writerow([f"{'CX'[arm]}{i + 1:02}", ARMS[arm], fold[i], *numbers])
    book.close()
    return stream.getvalue()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workbook", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if args.workbook:
        raw = args.workbook.read_bytes()
    else:
        with urlopen(URL, timeout=30) as response:
            raw = response.read()
    output = extract(raw)
    if args.write:
        PATIENTS.write_text(output)
    elif PATIENTS.read_text() != output:
        raise ValueError("Extracted records differ")
