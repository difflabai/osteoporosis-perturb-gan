"""Two human receptor assays. Keep structures and measured values in separate downloads."""

import argparse
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

T4 = "CHEMBL5339"
T1 = "CHEMBL4422"
COUNTS = {T4: 1778, T1: 3509}
BASE = "https://www.ebi.ac.uk/chembl/api/data/activity.json"
META = "activity_id,molecule_chembl_id,canonical_smiles,assay_chembl_id,assay_description,assay_type,assay_variant_accession,bao_label,document_chembl_id,document_year,standard_type,standard_units,target_chembl_id,data_validity_comment,potential_duplicate"
VALUES = "activity_id,target_chembl_id,standard_type,standard_units,standard_value,standard_relation"
CONTROLS = [
    "TUG-891",
    "TUG-1197",
    "GW9508",
    "TUG-905",
    "fasiglifam",
    "phytosphingosine",
    "docosahexaenoic acid",
    "alpha-linolenic acid",
]
SESSION = requests.Session()
SESSION.mount(
    "https://",
    HTTPAdapter(
        max_retries=Retry(
            total=4, backoff_factor=1.0, status_forcelist=[429, 500, 502, 503, 504]
        )
    ),
)


def fetch(dest, url, params=None):
    if not dest.exists():
        data = SESSION.get(url, params=params, timeout=(18, 130))
        data.raise_for_status()
        obj = data.json()
        dest.write_bytes(data.content)
        time.sleep(0.4)
    else:
        obj = json.loads(dest.read_bytes())
    return obj


def assay(folder, target, part):
    prefix = {"meta": "meta", "train": "old", "test": "new"}[part]
    params = {
        "target_chembl_id": target,
        "standard_type": "EC50",
        "standard_units": "nM",
        "limit": 1000,
        "only": META if part == "meta" else VALUES,
        "order_by": "activity_id",
    }
    if part != "meta":
        params["document_year__lte" if part == "train" else "document_year__gte"] = (
            2019 if part == "train" else 2020
        )
    rows = []
    n = 0
    while True:
        item = folder / f"{prefix}_{target}_EC50_{n}.json"
        d = fetch(item, BASE, {**params, "offset": n})
        assert d["activities"]
        rows.extend(d["activities"])
        n = len(rows)
        assert n == len({r["activity_id"] for r in rows})
        if n >= d["page_meta"]["total_count"]:
            break
    assert n == (COUNTS[target] if part == "meta" else d["page_meta"]["total_count"])
    return rows


def names(folder):
    items = []
    for name in CONTROLS:
        url = (
            "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/"
            + {
                "docosahexaenoic acid": "cid/445580",
                "alpha-linolenic acid": "cid/5280934",
            }.get(name, "name/" + quote(name, safe=""))
            + "/property/IsomericSMILES,InChIKey,Title,MolecularWeight/JSON"
        )
        obj = fetch(folder / (name.replace(" ", "_") + ".json"), url)
        (item,) = obj["PropertyTable"]["Properties"]
        items.append((name, item))
    return items


def source(folder, phase):
    meta = [r for t in COUNTS for r in assay(folder, t, "meta")]
    values = {r["activity_id"]: r for t in COUNTS for r in assay(folder, t, phase)}
    included = {
        r["activity_id"]
        for r in meta
        if (r["document_year"] <= 2019) == (phase == "train")
    }
    assert set(values) == included
    rows = []
    for r in meta:
        i = r["activity_id"]
        if i in included:
            n = values[i]
            for k in ("target_chembl_id", "standard_type", "standard_units"):
                assert r[k] == n[k]
            rows.append(
                {
                    **r,
                    "standard_value": n["standard_value"],
                    "standard_relation": n["standard_relation"],
                }
            )
    return rows


def digest(r):
    return hashlib.sha256(
        json.dumps(r, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--test", action="store_true")
    p.add_argument("--names", action="store_true")
    args = p.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    if args.names:
        print([(n, s["CID"]) for n, s in names(args.folder)])
    else:
        r = source(args.folder, "test" if args.test else "train")
        print(len(r), digest(r))
