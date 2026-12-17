"""Read a fixed open supplement using table lines, not the text flow across columns."""

import argparse
import gzip
import hashlib
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ROUND = ROOT.parent / "rounds/2026-12-17-formation-library"
SUPPLEMENT = "biomedicines-10-00426-s001.zip"
SOURCE = "https://pmc-oa-opendata.s3.amazonaws.com/PMC8962348.1/"
PINS = {
    SUPPLEMENT: "79a1051fd826c65883a23aee5ccdbdc45ea7efbec06245b08546138ce0ec1516",
    "double.pdf": "594d020af8daec78a7ccd1761a53c80a35ec3c743445c1617dd4031f06993106",
}


def read(path, **kw):
    return pd.read_csv(
        HERE / path,
        keep_default_na=False,
        float_precision="round_trip",
        low_memory=False,
        **kw,
    )


def stamp(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def emit(file, t, check=False):
    p = HERE / file
    if isinstance(t, dict):
        b = (
            json.dumps(t, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        ).encode()
    elif isinstance(t, bytes):
        b = t
    else:
        b = t.to_csv(index=False, lineterminator="\n", float_format="%.14g").encode()
    if p.suffix == ".gz":
        b = gzip.compress(b, mtime=0)
    if check:
        if p.read_bytes() != b:
            raise ValueError("Stale " + str(p))
    else:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b)


def lines(tmp, pdf, n):
    svg = tmp / "sheet.svg"
    subprocess.run(
        ["pdftocairo", "-f", str(n), "-l", str(n), "-svg", str(pdf), str(svg)],
        check=True,
    )
    marks = re.findall(
        r'<path fill-rule=.*? d="M ([.\d]+) ([.\d]+) L ([.\d]+) [.\d]+ L [.\d]+ ([.\d]+)',
        svg.read_text(),
    )
    return sorted(
        [
            (min(y, y2), max(y, y2))
            for x, y, x2, y2 in (map(float, t) for t in marks)
            if 20 < x < 23 and x2 - x < 2 and abs(y - y2) > 7.5
        ]
    )


def text_at(words):
    parts = []
    for yy in sorted({y for x, y, s in words}):
        parts.append(" ".join(s for x, y, s in sorted(words) if y == yy))
    return " ".join(parts).strip().replace("- ", "-")


def extract(source):
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        pdf = temp / "double.pdf"
        with zipfile.ZipFile(source / SUPPLEMENT) as z:
            if len(z.namelist()) != 1:
                raise ValueError("Unexpected archive")
            pdf.write_bytes(z.read(z.namelist()[0]))
        if (
            stamp(source / SUPPLEMENT) != PINS[SUPPLEMENT]
            or stamp(pdf) != PINS["double.pdf"]
        ):
            raise ValueError("Source mismatch")
        result = temp / "text.html"
        subprocess.run(["pdftotext", "-bbox", str(pdf), str(result)], check=True)
        pages = ET.parse(result).findall(".//{*}page")
        entries = []
        for n, page in enumerate(pages[:34], start=1):
            words = [
                (
                    (float(e.get("xMin")) + float(e.get("xMax"))) / 2,
                    round((float(e.get("yMin")) + float(e.get("yMax"))) / 2, 1),
                    e.text,
                )
                for e in page.findall(".//{*}word")
            ]
            positions = [
                (x, y, s)
                for x, y, s in words
                if re.fullmatch(r"[A-H](?:0[2-9]|1[01])", s or "")
                and (52 <= x < 74 or 326 <= x < 348)
            ]
            edges = lines(temp, pdf, n)
            for x, y, pos in positions:
                bounds = [(l, h) for l, h in edges if l - 0.5 <= y <= h + 0.5]
                if len(bounds) != 1:
                    raise ValueError(f"row at {n} {x} {y} {pos} {bounds} {edges[:2]}")
                lo, hi = bounds[0]
                left = x < 200

                def field(a, b, words=words, lo=lo, hi=hi):
                    return text_at(
                        [(i, j, s) for i, j, s in words if a <= i < b and lo <= j < hi]
                    )

                rack = field(20, 49) if left else field(298, 324)
                name = field(75, 189) if left else field(350, 450)
                alias = field(189, 296) if left else field(450, 565)
                if not rack.isdigit() or not name:
                    raise ValueError(f"Unreadable name {n} {rack} {pos} {name} {alias}")
                entries.append(
                    {
                        "location": f"{int(rack):02d}-{pos}",
                        "rack": int(rack),
                        "position": pos,
                        "page": n,
                        "name": name,
                        "alias": alias,
                    }
                )
    t = pd.DataFrame(entries).sort_values("location")
    expected = {
        f"{r:02d}-{x}{i:02d}"
        for r in range(1, 17)
        for x in "ABCDEFGH"
        for i in range(2, 12)
    }
    if len(t) != 1280 or set(t.location) != expected:
        raise ValueError(f"Missing {len(t)} {sorted(expected - set(t.location))[:7]}")
    return t


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    records = extract(a.source)
    emit("library.csv", records, a.check)
    print(len(records), "screen entries", records.name.nunique(), "different labels")
