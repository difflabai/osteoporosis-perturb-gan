"""Read two fracture trials and check forest-plot entries against their native images."""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree as ET

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent
BUCKET = "https://pmc-oa-opendata.s3.amazonaws.com/"
FILES = {
    "geriatric.xml": (
        "PMC12704675",
        "d85513f81b8e62683066d33e34f9cb9583b9abd6907f0f491869f5d7b315e825",
    ),
    "geriatric.pdf": (
        "PMC12704675",
        "16ef9f70ab8cb5b56e4f284afe8b440a0e89abfdc034b76e6791e58d9db0f7d4",
    ),
    "neck.xml": (
        "PMC13388592",
        "48089ed01bcc495a7651732290089df57850ce010976e884628196684ef2299b",
    ),
}
OUTCOMES = ["death", "pe", "proximal_dvt", "distal_dvt", "bleeding"]


def load(name, cache):
    accession, digest = FILES[name]
    if cache:
        raw = (cache / name).read_bytes()
    else:
        suffix = Path(name).suffix
        with urlopen(
            f"{BUCKET}{accession}.1/{accession}.1{suffix}", timeout=30
        ) as stream:
            raw = stream.read()
    assert hashlib.sha256(raw).hexdigest() == digest
    return raw


def table(xml, key):
    t = xml.find(f".//table-wrap[@id='{key}']")
    return [
        [" ".join("".join(c.itertext()).split()) for c in row]
        for row in t.findall(".//tr")
    ]


def ocr(img, psm):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return subprocess.check_output(
        ["tesseract", "stdin", "stdout", "--psm", str(psm)],
        input=buf.getvalue(),
        stderr=subprocess.DEVNULL,
    ).decode()


def read_row(image, idx, row):
    fields = [
        "aspirin_events",
        "aspirin_pct",
        "lmwh_events",
        "lmwh_pct",
        "difference_pct",
        "lower_pct",
        "upper_pct",
        "p",
    ]
    expected = [float(row[k]) for k in fields]
    n = r"(-?\d+(?:\.\d+)?)"
    pattern = re.compile(
        r"(\d+)\s*\(\s*"
        + n
        + r"\s*%\)\s*(\d+)\s*\(\s*"
        + n
        + r"\s*%\)\s*"
        + n
        + r"\s*%\s*\(\s*"
        + n
        + r"\s*%\s*to\s*"
        + n
        + r"\s*%\)\s*"
        + n
    )
    y = 437 if idx == 4 else 447
    left = image.crop((400, y - 6, 1163, y + 28))
    full = ocr(image, 6).splitlines()
    candidates = [s for s in full if s.lower().startswith("geriatric")]
    candidates.append(ocr(left.resize((1526, 68), Image.Resampling.LANCZOS), 7))
    assert any(
        [float(x) for x in m.groups()] == expected
        for s in candidates
        if (m := pattern.search(s))
    ), (idx, candidates)
    overall = next(s for s in full if s.lower().startswith("full sample"))
    counts = re.findall(r"(\d+)\s*\([\d.]+%", overall)
    assert [int(i) for i in counts[:2]] == [
        int(row[f"full_{arm}_events"]) for arm in ("aspirin", "lmwh")
    ]


def extract(cache):
    g = ET.fromstring(load("geriatric.xml", cache))
    t2 = table(g, "T2")
    assert "Aspirin" in t2[0][2] and "LMWH" in t2[0][3]
    subgroup = next(r for r in t2 if r[0].startswith("Geriatric"))
    assert [int(v.split()[0]) for v in subgroup[1:]] == [731, 374, 357]
    with (ROOT / "fracture_figures.csv").open() as f:
        figures = list(csv.DictReader(f))
    assert [row["outcome"] for row in figures] == OUTCOMES
    with pymupdf.open(stream=load("geriatric.pdf", cache), filetype="pdf") as doc:
        images = [
            doc.extract_image(i[0])
            for page in doc
            for i in page.get_images()
            if i[2] == 2071
        ]
        assert len(images) == len(figures)
        for i, (im, row) in enumerate(zip(images, figures, strict=True)):
            read_row(Image.open(io.BytesIO(im["image"])), i, row)
    with (ROOT / "complement.csv").open() as f:
        complement = list(csv.DictReader(f))
    expected = [
        (r["outcome"], arm, n, int(r[f"full_{arm}_events"]) - int(r[f"{arm}_events"]))
        for r in figures
        for arm, n in (("aspirin", 6101 - 374), ("lmwh", 6110 - 357))
    ]
    assert expected == [
        (r["outcome"], r["arm"], int(r["total"]), int(r["events"])) for r in complement
    ]
    neck = ET.fromstring(load("neck.xml", cache))
    dvt = table(neck, "Tab4")
    bleed = table(neck, "Tab5")
    surgery = table(neck, "Tab6")
    cohorts = {}
    for index, name in enumerate(("Aspirin", "LMWH", "Rivaroxaban"), 1):
        row, br = dvt[index], bleed[index + 1]
        assert row[1] == br[0] == name
        total, dv = int(row[4]), int(row[2].split()[0])
        minor, major = int(br[1]), int(br[2])
        assert dv + int(row[3]) == total and minor + major == int(br[3].split()[0])
        subgroup_rows = [r for r in dvt[4:] if r[1] == name]
        bleeding_rows = [r for r in surgery[1:] if r[1] == name]
        assert sum(int(r[2].split()[0]) for r in subgroup_rows) == dv
        assert sum(int(r[4]) for r in subgroup_rows) == total
        assert sum(int(r[2].split()[0]) for r in bleeding_rows) == minor + major
        cohorts[name] = {
            "total": total,
            "any_dvt": dv,
            "minor_bleeding": minor,
            "major_bleeding": major,
            "any_bleeding": minor + major,
        }
    text = " ".join(" ".join(neck.itertext()).split())
    for phrase in (
        "all of which were distal muscular vein thrombosis",
        "no cases of symptomatic proximal DVT or PE",
        "block size = 6",
        "not prospectively registered",
        "No patients were lost to follow-up",
    ):
        assert phrase in text
    for arm in cohorts.values():
        arm["symptomatic_proximal_dvt"] = 0
        arm["symptomatic_pe"] = 0
    return cohorts


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result = json.dumps(extract(args.cache), indent=2, sort_keys=True) + "\n"
    path = ROOT / "femoral_neck.json"
    if args.write:
        path.write_text(result)
    else:
        assert path.read_text() == result
    print(
        "Verified the five geriatric figure rows, disjoint training cohort and femoral-neck trial tables."
    )
