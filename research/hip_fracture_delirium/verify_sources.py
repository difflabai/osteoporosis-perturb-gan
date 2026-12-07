"""Check Boston's integer reconstruction and the original Oslo supplementary table."""

import hashlib
import io
import itertools
import re
import xml.etree.ElementTree as ET
from urllib.request import urlopen
from zipfile import ZipFile

from data import trial_data

OSLO = "https://pmc-oa-opendata.s3.amazonaws.com/PMC4022270.1/1741-7015-12-63-S1.docx"
SHA = "2e04ab19df82cc02bc0caa85dd3eb90caf760c0c3b1e0625e93d6bb1bb6914e6"


def check_boston():
    n, e, _ = trial_data("boston")
    for i, (group, total, percentages) in enumerate(
        [("no dementia", 64, (36, 19)), ("dementia", 50, (69, 62))]
    ):
        counts = e[2 * i : 2 * i + 2]
        possibilities = [
            [k for k in range(max(1, count), total) if abs(100 * count / k - pct) < 0.5]
            for count, pct in zip(counts, percentages)
        ]
        matching = [
            pair for pair in itertools.product(*possibilities) if sum(pair) == total
        ]
        if matching != [tuple(n[2 * i : 2 * i + 2])]:
            raise ValueError(f"Non-unique Boston denominators for {group}")
    assert e.tolist() == [10, 7, 20, 13]


def check_oslo():
    blob = urlopen(OSLO, timeout=25).read()
    if hashlib.sha256(blob).hexdigest() != SHA:
        raise ValueError("Oslo supplement changed")
    with ZipFile(io.BytesIO(blob)) as z:
        doc = ET.fromstring(z.read("word/document.xml"))
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    rows = [
        [
            "".join(s.text or "" for s in cell.findall(".//w:t", ns))
            for cell in r.findall("w:tc", ns)
        ]
        for r in doc.findall(".//w:tbl", ns)[1].findall("w:tr", ns)
    ]
    event_row = next(row for row in rows if row[0].startswith("Delirium any time"))
    order = [2, 1, 5, 4]  # usual, geriatric within each dementia group
    enrolled = [int(re.search(r"n=(\d+)", rows[1][i]).group(1)) for i in order]
    events = [int(event_row[i].split()[0]) for i in order]
    text = " ".join(
        "".join(s.text or "" for s in para.findall(".//w:t", ns))
        for para in doc.findall(".//w:p", ns)
    )
    if (
        "No dementia: CAM was missing in one patient from orthopaedic ward. Dementia: CAM was missing in three patients from the orthopaedic ward"
        not in " ".join(text.split())
    ):
        raise ValueError("Check Oslo footnote a for CAM availability")
    totals, stored, _ = trial_data("oslo")
    assert (totals + [1, 0, 3, 0]).tolist() == enrolled and stored.tolist() == events


if __name__ == "__main__":
    check_boston()
    check_oslo()
    print("Verified Boston subgroup denominators and Oslo supplement 1b")
