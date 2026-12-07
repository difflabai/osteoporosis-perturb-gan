"""Verify source transcriptions, reported angles, and held-out forecast arithmetic."""

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

import numpy as np
from openpyxl import load_workbook
from score import ROOT

S3 = "https://pmc-oa-opendata.s3.amazonaws.com"
SOURCES = {
    "two.xml": f"{S3}/PMC6638737.1/PMC6638737.1.xml",
    "three.xml": f"{S3}/PMC10683994.1/PMC10683994.1.xml",
    "activity.xlsx": f"{S3}/PMC13496457.1/pone.0352276.s002.xlsx",
    "olerud0.pdf": "https://ndownloader.figshare.com/files/48954007",
    "profher2.html": "https://eprints.whiterose.ac.uk/id/eprint/248402/",
}


def flat(node):
    return " ".join("".join(node.itertext()).split())


def check(cache):
    cache.mkdir(exist_ok=True, parents=True)
    for name, url in SOURCES.items():
        path = cache / name
        if not path.exists():
            with urlopen(
                Request(url, headers={"User-Agent": "study-source-verification/1.0"}),
                timeout=45,
            ) as response:
                path.write_bytes(response.read())
    data = json.loads((ROOT / "observations.json").read_text())

    def source_rows(name):
        return {
            g["arm"]: (g["events"], g["total"])
            for g in json.loads((ROOT / "sources" / f"{name}.json").read_text())[
                "groups"
            ]
        }

    small = flat(ET.parse(cache / "two.xml").getroot().find("body"))
    assert (
        "44 patients were assigned to undergo operative treatment with a locking plate and 44 to non-operative treatment"
        in small
    )
    assert (
        "there were 3 complications. They all occurred in the operative group and required subsequent surgery"
        in small
    )
    assert "In the non-operative group, there were no complications" in small
    assert source_rows("two") == {"plate": (3, 44), "nonoperative": (0, 44)}
    table = ET.parse(cache / "three.xml").find(
        ".//table-wrap[@id='pmed.1004308.t003']//table"
    )
    rows = [[flat(c) for c in r] for r in table.findall(".//tr")]
    totals = [int(c.split("=")[-1]) for c in rows[0][1:]]
    events = [
        int(c.split()[0])
        for c in next(r for r in rows if r[0] == "Further surgery")[1:]
    ]
    assert dict(
        zip(
            ("nonoperative", "plate", "hemiarthroplasty"),
            zip(events, totals),
            strict=True,
        )
    ) == source_rows("complex")
    path = cache / "olerud0.pdf"
    pages = subprocess.check_output(
        ["pdftotext", "-layout", str(path), "-"], text=True
    ).split("\f")
    text = " ".join(" ".join(pages).split())
    assert (
        "angle of 135º ± 20º and a dorsal/ventral angle of 0º ± 25º was achieved in 25 patients"
        in text
    )
    sw = data["swedish_plate"]
    assert "Locking plate Non-operative n = 30 n = 29" in text
    assert "Hemiarthroplasty Non-operative p n = 27 n = 28" in text
    assert sw["included"] == {"plate": 30, "nonoperative": 29}
    assert data["swedish_hemi"]["included"] == {
        "hemiarthroplasty": 27,
        "nonoperative": 28,
    }
    block = (
        next(p for p in pages if "Table 9. Data on the 10" in p)
        .split("Table 9. Data on the 10")[1]
        .split("M = male")[0]
    )
    extracted = []
    for line in block.splitlines():
        if not re.match(r"^(?:LP|NO)\s", line):
            continue
        nums = re.search(r"(-?\d+)°/(-?\d+)°", line)
        angles = list(map(int, nums.groups())) if nums else [None, None]
        month = float(line.split()[-2])
        extracted.append(
            ["plate" if line.startswith("LP") else "nonoperative", month, *angles]
        )
    assert extracted == sw["revisions"]
    block = (
        next(p for p in pages if "Table 12. Data on the 4" in p)
        .split("Table 12. Data on the 4")[1]
        .split("HA =")[0]
    )
    months = {"hemiarthroplasty": [], "nonoperative": []}
    for line in block.splitlines():
        if re.match(r"^(?:HA|NO)\s", line):
            months[
                "hemiarthroplasty" if line.startswith("HA") else "nonoperative"
            ].append(float(line.split()[-2]))
    assert months == data["swedish_hemi"]["revision_months"]

    wb = load_workbook(cache / "activity.xlsx", read_only=True, data_only=True)
    try:
        rows = {r[0]: r[1:] for r in wb["Continuous"].values}
        activity = data["accelerometry"]
        assert rows["age"][0] == activity["participants"]
        assert (
            rows["dash_12kk"][0] == activity["dash_n"]
            and float(rows["dash_12kk"][2].split()[0]) == activity["dash_median"]
        )
        loose, strict = (rows[n] for n in ("axMOD1845", "axMOD57104"))
        assert loose[0] == strict[0] == activity["arm_n"]
        assert float(loose[3].split("–")[0]) == activity["dibben_min"]
        assert float(strict[2].split("–")[-1].rstrip("]")) == activity["sanders_q3"]
        assert [float(x[2].split()[0]) for x in (loose, strict)] == [
            activity["dibben_median"],
            activity["sanders_median"],
        ]
    finally:
        wb.close()
    html = (cache / "profher2.html").read_text()
    for term in (
        "356 participants",
        "RSA n=147, HA n=137, NS n=72",
        "1·4 points",
        "−2·0 to 4·9",
        "serious adverse events",
    ):
        assert term in html, term


def independent_scores():
    results = json.loads((ROOT / "results.json").read_text())
    for t in results["transfers"].values():
        pair = t["observed_events_and_totals"]
        labels = np.concatenate([np.arange(n) < a for a, n in pair])
        for row in t["checkpoints"].values():
            for v in row.values():
                p = np.repeat(v["risks"], [n for _, n in pair])
                np.testing.assert_allclose(
                    np.mean((labels - p) ** 2), v["brier"], rtol=0, atol=1e-14
                )
    for t in results["randomized_difference_bounds"].values():
        assert (
            t["min"] > 0
            and t["extra_comparator_events_to_erase_excess"]
            > t["unreported_comparator_outcomes"]
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        check(args.cache or Path(tmp))
    independent_scores()
    print(
        "Verified the NITEP arm data, Swedish revision records, movement summaries, PROFHER-2 and Brier arithmetic."
    )
