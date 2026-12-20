"""Read only identities in S1 Table and cache public name lookups, without outcomes."""

import argparse
import hashlib
import json
import re
import time
import unicodedata
from pathlib import Path
from urllib.parse import quote

import openpyxl
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent / "osteoblasts"
BOOK = "pone.0194224.s001.xlsx"
VERSION = "daab3b381815582a3112e3ee28749ff0912ee2380fdc5360855afdf072d62856"
HOME = "https://pmc-oa-opendata.s3.amazonaws.com/PMC5868798.1/"
API = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
SIZES = [320, 320, 320, 126, 320, 320, 320, 168]


def sheet(folder, which=0):
    file = folder / BOOK
    if not file.exists():
        r = requests.get(HOME + BOOK, timeout=75)
        r.raise_for_status()
        file.write_bytes(r.content)
    if hashlib.sha256(file.read_bytes()).hexdigest() != VERSION:
        raise ValueError("Wrong supplement")
    book = openpyxl.load_workbook(file, read_only=True, data_only=True)
    if book.sheetnames != ["Data5 cell lines", "Sort_FOB<others"]:
        raise ValueError("Sheet identity")
    try:
        return list(book.worksheets[which].values)
    finally:
        book.close()


def clean(s):
    s = unicodedata.normalize("NFC", s.strip()).replace("Â·", "·")
    return " ".join(s.split())


def extract(table):
    cols = [j for j, v in enumerate(table[3]) if v == "FOB"]
    if len(cols) != 8:
        raise ValueError("Number of plates")
    rows = []
    for k, (idx, n) in enumerate(zip(cols, SIZES, strict=True)):
        if table[2][idx] != "2.5 uM" or table[1][idx] != "% Inhibition":
            raise ValueError("Column or level")
        plate = f"D{335 + k}"
        group = []
        for i, t in enumerate(table):
            if t[idx - 3] != plate:
                continue
            well, name = t[idx - 2 : idx]
            if (
                not re.fullmatch(r"[A-P]\d{1,2}", well)
                or not isinstance(name, str)
                or not name.strip()
            ):
                raise ValueError("Missing position or name")
            group.append(
                {
                    "plate": plate,
                    "well": well,
                    "row": i + 1,
                    "column": idx + 1,
                    "source": name,
                    "query": clean(name),
                }
            )
        if len(group) != n:
            raise ValueError("Well count")
        rows.extend(group)
    x = pd.DataFrame(rows)
    if x.duplicated(["plate", "well"]).any():
        raise ValueError("Duplicate position")
    return x


def code(q):
    return re.fullmatch(r"CPD\d+", q, re.IGNORECASE) is not None


def path(folder, q):
    return folder / "pubchem" / (hashlib.sha256(q.encode()).hexdigest() + ".json")


def fetch(session, folder, q):
    f = path(folder, q)
    if f.exists() or code(q):
        return
    url = API + quote(q, safe="") + "/property/SMILES,InChIKey,Title/JSON"
    for i in range(5):
        # One worker. Respect the public dynamic traffic controls.
        time.sleep(0.35 if i == 0 else 3 * 2**i)
        try:
            r = session.get(url, timeout=45)
            if r.status_code in (400, 404):
                records = []
            else:
                r.raise_for_status()
                records = r.json()["PropertyTable"]["Properties"]
            body = {"query": q, "status": r.status_code, "records": records}
            tmp = f.with_suffix(".part")
            tmp.write_text(json.dumps(body, sort_keys=True) + "\n")
            tmp.replace(f)
            h = r.headers.get("X-Throttling-Control", "")
            if "Red" in h:
                time.sleep(10)
            elif "Yellow" in h:
                time.sleep(2)
            return
        except (requests.RequestException, KeyError, ValueError) as ex:
            print("retry", type(ex).__name__, i, flush=True)
    print("unresolved", f.stem, flush=True)


def collect(folder):
    folder.mkdir(exist_ok=True, parents=True)
    rows = extract(sheet(folder))
    (folder / "pubchem").mkdir(exist_ok=True)
    with requests.Session() as client:
        ids = rows["query"].drop_duplicates().tolist()
        for i, q in enumerate(ids):
            fetch(client, folder, q)
            if i % 50 == 0:
                print(i, len(ids), flush=True)
    pending = [q for q in ids if not code(q) and not path(folder, q).is_file()]
    if pending:
        raise ValueError(f"{len(pending)} pending, rerun after checking the service")
    print("done", len(ids), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    collect(p.parse_args().folder)
