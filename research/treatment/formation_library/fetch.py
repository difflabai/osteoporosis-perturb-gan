"""Retrieve each publicly printed primary name once with rate limiting and retries."""

import argparse
import json
import time
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests

from library import emit, read

BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"


def collect(folder):
    folder.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": "DiffLab public bone-screen research (https://github.com/difflabai/osteoporosis-perturb-gan)"
        }
    )
    labels = read("library.csv").drop_duplicates("name")
    for turn in range(4):
        start = 0
        pending = 0
        for j, r in enumerate(labels.itertuples()):
            f = folder / (r.location + ".json")
            if f.exists():
                m = json.loads(f.read_text())
                if m["name"] != r.name:
                    raise ValueError("Label changed")
                if m["status"] in [200, 404, 400]:
                    continue
            url = (
                BASE
                + quote(r.name, safe="")
                + "/property/SMILES,InChIKey/JSON?name_type=complete"
            )
            time.sleep(max(0, start + 0.31 - time.monotonic()))
            start = time.monotonic()
            try:
                z = session.get(url, timeout=25)
                status = z.status_code
                if status == 200:
                    results = z.json()["PropertyTable"]["Properties"]
                elif status == 404 and "PUGREST.NotFound" in z.text:
                    results = []
                else:
                    results = []
                    if status == 404:
                        status = 0
                throttle = z.headers.get("X-Throttling-Control", "")
                if status == 429 or "Red" in throttle or "Black" in throttle:
                    time.sleep(15)
                elif "Yellow" in throttle:
                    time.sleep(0.7)
            except (requests.RequestException, ValueError, KeyError):
                status = 0
                results = []
            if status not in [200, 404, 400]:
                pending += 1
            meta = {"name": r.name, "status": status, "results": results}
            cache = f.with_suffix(".tmp")
            cache.write_text(json.dumps(meta, ensure_ascii=False) + "\n")
            cache.replace(f)
            if j % 100 == 0:
                print(turn, j, pending, flush=True)
        if not pending:
            break
        time.sleep(8)
    rows = []
    for r in labels.itertuples():
        meta = json.loads((folder / (r.location + ".json")).read_text())
        for hit in meta["results"] or [{}]:
            rows.append(
                {
                    "name": r.name,
                    "status": meta["status"],
                    "cid": hit.get("CID", ""),
                    "smiles": hit.get("SMILES", ""),
                    "inchi": hit.get("InChIKey", ""),
                }
            )
    t = pd.DataFrame(rows)
    print(t.status.value_counts().to_dict(), len(t))
    emit("pubchem.csv.gz", t)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    collect(**vars(p.parse_args()))
