"""Read published tables and figure, then check the trial's current results status."""

import argparse
import hashlib
import io
import re
from pathlib import Path

import numpy as np
import requests
from bs4 import BeautifulSoup
from PIL import Image
from score import read

FIGURE = (
    "https://media.springernature.com/full/springer-static/image/"
    "art%3A10.1038%2Fs41598-020-59143-8/MediaObjects/41598_2020_59143_Fig3_HTML.png"
)
FIGURE_SHA = "00a6b7144bdf66244e4be23bca70ba3e4902ec0be30bb75e2556dbf16d5314a0"


def fetch(url):
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.content


def published_table(article, number):
    for table in article.find_all("table-wrap"):
        if table.label.get_text(strip=True).rstrip(".") == f"Table {number}":
            return [
                [
                    " ".join(c.get_text(" ", strip=True).split())
                    for c in row.find_all(["th", "td"])
                ]
                for row in table.find_all("tr")
            ]
    raise ValueError(f"Table {number} missing")


def numbers(row, cols):
    return np.array([int(re.match(r"\d+", row[i]).group()) for i in cols])


def titled(rows, title):
    return next(row for row in rows if row[0].startswith(title))


def denominators(row):
    return np.array([int(n) for n in re.findall(r"n\s*=\s*(\d+)", "|".join(row))])


def renal_groups(values):
    return np.array([sum(values[:3]), *values[3:]])


def verify_tables(tw, jp, block):
    t = published_table(tw, 1)
    n = denominators(t[0])
    mild, severe = [
        numbers(titled(t, key), [1, 3, 5])
        for key in ("Mild hypocalcemia", "Severe hypocalcemia")
    ]
    np.testing.assert_array_equal(
        np.column_stack([n - mild - severe, mild, severe]), read("taiwan")["counts"]
    )
    care = published_table(tw, 3)
    np.testing.assert_array_equal(denominators(care[0]), [132, 119])
    for key, expected in [("Hypocalcemia", [25, 12]), ("Severe hypocalcemia", [9, 1])]:
        np.testing.assert_array_equal(numbers(titled(care, key), [1, 3]), expected)

    j = published_table(jp, 2)
    n = renal_groups(denominators(j[1]))
    grade1, grade2, grade3 = [
        renal_groups(numbers(titled(j, label), range(1, 6)))
        for label in ("Grade 1 (", "Grade 2 (", "Grade 3–5")
    ]
    np.testing.assert_array_equal(grade1, read("japan")["range_8_to_8_5"])
    np.testing.assert_array_equal(
        np.column_stack([n - grade2 - grade3, grade2, grade3]), read("japan")["counts"]
    )
    assert (
        "in nine of them" in jp.get_text(" ", strip=True)
        and read("japan")["dialysis_below_7_5"] == 9
    )

    b = published_table(block, 4)
    total = denominators(b[2])[:-1]
    events = sum(
        numbers(titled(b, key), range(1, 6))
        for key in ("Calcium 7.5 to", "Calcium <7.5")
    )
    np.testing.assert_array_equal(renal_groups(total), read("block")["total"])
    np.testing.assert_array_equal(renal_groups(events), read("block")["below_8"])


def onset_bars(payload):
    if hashlib.sha256(payload).hexdigest() != FIGURE_SHA:
        raise ValueError("Publisher figure changed; recheck the calibration")
    raster = np.array(Image.open(io.BytesIO(payload)).convert("L"))
    # Both subplots use the left axis; the HD zero baseline is two pixels higher.
    zero, twenty, left_zero = 1709, 1387, 1711
    counts = []
    for x in (695, 713, 749, 838, 928, 998):
        estimates = set()
        for dx in (-1, 0, 1):
            top = int(np.flatnonzero(raster[1405:zero, x + dx] < 120)[0]) + 1405
            for dy in (-1, 0, 1):
                estimates.add(
                    round((zero + dy - top) / (left_zero - twenty) * 0.2 * 121)
                )
        if len(estimates) != 1:
            raise ValueError("Bar count ambiguous at native resolution")
        counts.append(estimates.pop())
    np.testing.assert_array_equal(counts, [6, 12, 2, 7, 5, 7])
    total = (
        sum(np.array(read("japan")["counts"])[-1, 1:])
        + read("japan")["range_8_to_8_5"][-1]
    )
    print(
        f"Figure 3b approximate counts {counts}, total {sum(counts)} vs Table 2 total {total}. Late three bars {sum(counts[-3:])}."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache",
        type=Path,
        help="Folder for reusable copies of public tables and figure",
    )
    parser.add_argument(
        "--registry",
        action="store_true",
        help="Check the current registry for a results posting",
    )
    args = parser.parse_args()

    def data(name, url):
        path = args.cache / name if args.cache else None
        if path and path.exists():
            return path.read_bytes()
        payload = fetch(url)
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        return payload

    studies = []
    for short, pmc in [
        ("tw", "PMC9914883"),
        ("jp", "PMC7016112"),
        ("block", "PMC3505375"),
    ]:
        url = f"https://pmc-oa-opendata.s3.amazonaws.com/{pmc}.1/{pmc}.1.xml"
        studies.append(BeautifulSoup(data(f"{short}.xml", url), "xml"))
    verify_tables(*studies)
    onset_bars(data("fig3.png", FIGURE))
    if args.registry:
        import json

        registry = json.loads(
            fetch("https://clinicaltrials.gov/api/v2/studies/NCT05096195")
        )
        status = registry["protocolSection"]["statusModule"]
        print(
            "PREFERRED-1",
            status["overallStatus"],
            "last posted update",
            status["lastUpdatePostDateStruct"]["date"],
            "results posted",
            registry["hasResults"],
        )
    print("Checked all training and external counts against the primary tables")
