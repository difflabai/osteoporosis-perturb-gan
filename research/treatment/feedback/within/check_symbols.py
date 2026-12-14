"""Check exact symbol coverage for the two reported RG108 contrasts in Table S2."""

import argparse
import ast
import csv
import hashlib
import io
import zipfile
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
BOOK = "Supplementary Table S2.xlsx"
DIGEST = "2f9fd09f1d8b226cb5c5281ebfd0888da0e26a4af80c49308f5833fe22232ea3"


def symbols(text, count):
    vals = ast.literal_eval(text)
    if not isinstance(vals, list) or not all(isinstance(x, str) for x in vals):
        raise ValueError("Malformed list")
    if len(set(vals)) != count or len(vals) != count:
        raise ValueError("Inconsistent gene counts")
    return set(vals)


def coverage(sheet, ref):
    genes, changes = set(), set()
    for row in sheet.iter_rows(min_row=2, values_only=True):
        if all(v is None for v in row):
            continue
        annotation, tested, modulated, _, ndiff, nall = row
        names = symbols(tested, nall)
        diff = symbols(modulated, ndiff)
        if not annotation or not diff <= names:
            raise ValueError("Unexpected pathway members")
        genes.update(names)
        changes.update(diff)
    return [
        sheet.title,
        len(genes),
        len(genes & ref),
        len(changes),
        len(changes & ref),
        " | ".join(sorted(changes & ref)),
    ]


def run(path, write):
    with zipfile.ZipFile(path) as z:
        raw = z.read(BOOK)
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Wrong Table S2")
    book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    with (ROOT.parents[1] / "mechanisms/direction.csv").open() as f:
        ref = {r["gene"] for r in csv.DictReader(f)}
    if len(ref) != 978:
        raise ValueError("Wrong landmark panel")
    expected = ["Legend", "RG108 T7 vs DMSO T7", "RG108 T21 vs DMSO T21"]
    if book.sheetnames != expected:
        raise ValueError("Changed contrasts")
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(
        [
            "comparison",
            "listed",
            "listed_shared",
            "modulated",
            "modulated_shared",
            "shared_names",
        ]
    )
    table.writerows(coverage(s, ref) for s in book.worksheets[1:])
    book.close()
    result = ROOT / "gene_overlap.csv"
    if write:
        result.write_text(out.getvalue())
    if result.read_text() != out.getvalue():
        raise ValueError("Changed source comparison")
    print(out.getvalue(), end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("supplement", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    run(args.supplement, args.write)
