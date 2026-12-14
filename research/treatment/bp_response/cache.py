"""Cache public matrices by checksum from the authors' published OSF read-only link."""

import argparse
import csv
import hashlib
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

import requests

HERE = Path(__file__).resolve().parent
URL = "https://api.osf.io/v2/nodes/qwgfr/files/osfstorage/"
PAPER = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10895260.1/PMC10895260.1.txt"
GROUPS = {"Normal": 5, "BP-Failure": 7, "BP-Success": 5}


def cache(folder):
    folder.mkdir(parents=True, exist_ok=True)
    paper = folder / "PMC10895260.1.txt"
    if not paper.exists():
        r = requests.get(PAPER, timeout=60)
        r.raise_for_status()
        paper.write_bytes(r.content)
    link = re.search(r"osf.io/qwgfr/\?view_only=(\w+)", paper.read_text())[1]

    def listing(url):
        assert urlsplit(url).netloc == "api.osf.io"
        r = requests.get(url, params={"view_only": link, "page[size]": 100}, timeout=60)
        if not r.ok:
            raise RuntimeError(f"Public OSF listing returned HTTP {r.status_code}")
        assert not r.json()["links"].get("next")
        return r.json()["data"]

    records = []
    for item in listing(URL):
        group = item["attributes"]["name"]
        entries = listing(item["relationships"]["files"]["links"]["related"]["href"])
        assert len(entries) == GROUPS[group]
        for entry in entries:
            meta = entry["attributes"]
            digest = meta["extra"]["hashes"]["sha256"]
            assert re.fullmatch("[0-9a-f]{64}", digest)
            assert meta["name"].lower().endswith(".csv")
            records.append((group, digest, meta["size"], entry["links"]["download"]))
    assert len({r[1] for r in records}) == len(records) == 17
    out = folder / "index.csv"
    with out.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["group", "sha256", "bytes"])
        writer.writerows(r[:3] for r in sorted(records))

    def fetch(row):
        group, sha, size, url = row
        assert urlsplit(url).netloc in {"osf.io", "files.osf.io"}
        p = folder / (sha + ".csv")
        if p.exists():
            assert (
                p.stat().st_size == size
                and hashlib.sha256(p.read_bytes()).hexdigest() == sha
            )
            return
        for attempt in range(3):
            tmp = p.with_suffix(".part")
            try:
                with requests.get(
                    url.split("?")[0],
                    params={"view_only": link},
                    stream=True,
                    timeout=(15, 120),
                ) as r:
                    if not r.ok:
                        print(group, "HTTP", r.status_code, flush=True)
                        continue
                    h = hashlib.sha256()
                    with tmp.open("wb") as f:
                        for block in r.iter_content(2**20):
                            h.update(block)
                            f.write(block)
                    if tmp.stat().st_size == size and h.hexdigest() == sha:
                        tmp.replace(p)
                        print(group, sha[:8], "verified", flush=True)
                        return
                    print("Unexpected size or checksum", sha[:8], flush=True)
            except requests.RequestException as err:
                print(type(err).__name__, sha[:8], attempt, flush=True)
        raise RuntimeError("Download failed for " + sha[:8])

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(fetch, records))
    print("Verified", len(records), "matrices")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    cache(p.parse_args().folder)
