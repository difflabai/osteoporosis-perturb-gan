"""Read the Ontario derivation or internal holdout from FRS Tables 2 and 4."""

import argparse
import hashlib
import re
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

HERE = Path(__file__).resolve().parent
PAPERS = {
    "dev": (
        "PMC5588955.1",
        "f85840e93ba4a7fa07915f8e78ed504f69b5fc3275cdd6b53cc51306bea2eb5b",
    ),
    "test": (
        "PMC6307179.1",
        "ae5d2de36b2066aca8e3ae0aa2d8c167c1f9b3a0426bfa9778d9dbcfd71eda52",
    ),
}


def paper(folder, key):
    ident, sha = PAPERS[key]
    path = folder / f"{key}.xml"
    if not path.exists():
        folder.mkdir(exist_ok=True, parents=True)
        url = f"https://pmc-oa-opendata.s3.amazonaws.com/{ident}/{ident}.xml"
        with urlopen(url, timeout=30) as response:
            b = response.read()
        assert hashlib.sha256(b).hexdigest() == sha
        path.write_bytes(b)
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha
    return ET.parse(path)


def records(root, table_id):
    return [
        [" ".join("".join(c.itertext()).split()) for c in tr]
        for tr in root.findall(f".//table-wrap[@id='{table_id}']//tbody/tr")
    ]


def table(frame, name, write):
    text = frame.to_csv(index=False, lineterminator="\n", float_format="%.11g")
    path = HERE / name
    if write:
        path.write_text(text)
    else:
        assert path.read_text() == text, name


def count_range(n, percent):
    r = Decimal(percent)
    half = Decimal(1).scaleb(r.as_tuple().exponent) / 2
    low = max(
        0, int(((r - half) * n / 100).to_integral_value(rounding="ROUND_CEILING"))
    )
    high = min(
        n, int(((r + half) * n / 100).to_integral_value(rounding="ROUND_CEILING")) - 1
    )
    return low, high


def ontario(folder, subset, write):
    root = paper(folder, "dev")
    rows = []
    column = {"development": 2, "internal": 3}[subset]
    for counts, risks in zip(records(root, "T4"), records(root, "T2"), strict=True):
        assert counts[0] == risks[0]
        level = int(counts[0][-1])
        n = int(re.search(r"\((\d+)\)", counts[column])[1])
        low, high = count_range(n, risks[column])
        nearest = round(n * float(risks[column]) / 100)
        rows.append((level, n, risks[column], nearest, low, high))
    frame = pd.DataFrame(
        rows,
        columns=["level", "residents", "printed_percent", "hip", "hip_low", "hip_high"],
    )
    assert frame.residents.sum() == {"development": 22386, "internal": 7462}[subset]
    assert (frame.hip.between(frame.hip_low, frame.hip_high)).all()
    table(frame, subset + ".csv", write)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("subset", choices=["development", "internal"])
    cli.add_argument("--write", action="store_true")
    a = cli.parse_args()
    ontario(a.folder, a.subset, a.write)
