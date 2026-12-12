"""Resolve the 73 plot labels and 84 table rows without accessing validation figures."""

import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import requests
from rdkit import Chem
from rdkit.Chem.MolStandardize import rdMolStandardize as standard
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

HERE = Path(__file__).resolve().parent
# Names from the paper, rendered in ASCII for the corresponding PubChem
# parent when the figure gives a formulation or an alternate spelling.
ALIASES = {
    "DAPT": "DAPT",
    "Go 6983": "Go 6983",
    "NVP-BSK805 2HCl": "NVP-BSK805",
    "ZM 39923 HCl": "ZM 39923",
    "BIO": "6-Bromoindirubin-3'-oxime",
    "AG-490": "Tyrphostin B42",
    "Y-27632 2HCl": "Y-27632 dihydrochloride",
    "CHIR-99021 HCl": "CHIR99021",
    "S-Ruxolitinib": "S-Ruxolitinib",
    "Astragaloside A": "Astragaloside A",
    "LY2157299": "Galunisertib",
    "LY2784544": "Gandotinib",
    "TG101348": "Fedratinib",
    "Ro 31-8220 Mesylate": "Ro 31-8220",
    "M 344": "M344",
    "Resveratol": "Resveratrol",
    "Octyl-α-ketoglutarate": "Octyl alpha-ketoglutarate",
    "MI-2 (hydrochloride)": "Menin-MLL inhibitor MI-2",
    "3-amino Benzamide": "3-Aminobenzamide",
    "4-iodo-SAHA": "4-Iodo-SAHA",
    "2′,3′,5′-triacetyl-5-Azacytidine": "10302-78-0",
    "JGB1741": "1256375-38-8",
    "Garcinol": "78824-30-3",
    "C646": "328968-36-1",
    "SIRT1/2 Inhibitor IV": "Cambinol",
    "MI-nc (hydrochloride)": "MI-nc hydrochloride",
    "AMI-1 (sodium salt)": "20324-87-2",
    "(—)-JQ1": "(-)-JQ1",
    "ITF 2357": "Givinostat",
    "GSKJ2 (sodium salt)": "GSK-J2",
    "GSK 343": "GSK343",
    "MS-275": "Entinostat",
    "CBHA": "174664-65-4",
    "BSI-201": "Iniparib",
    "2,4-DPD": "41438-38-4",
    "DMOG": "Dimethyloxalylglycine",
}


def labels(folder):
    path = folder / "PMC6215020.1.txt"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "50db65e19f72e4aeb3ddab48c9e1d1456aea5bf03cbd75e5c40ab425e389315b"
    )
    stem = path.read_text().split("List of drugs screened")[1].split("\n\n")[0]
    names = {
        int(i): s.strip() for i, s in re.findall(r"\(?(\d{1,2})\)\s+([^\t\n]+)", stem)
    }
    assert (
        sorted(names) == list(range(1, 85)) and names[56] == names[57] == "Oxamflatin"
    )
    first = (HERE / "signal.txt").read_text().strip().splitlines()
    assert len(first) == 73 and first[63] == "Quercetin"
    n = []
    for series, items in [
        ("signaling", dict(enumerate(first, start=1))),
        ("epigenetic", names),
    ]:
        for i, s in sorted(items.items()):
            trial = ALIASES.get(
                s,
                re.sub(
                    r" \((?:tri[fF]luoroacetate salt|hydrochloride hydrate|hydrochloride|sodium salt)\)$",
                    "",
                    s,
                ),
            )
            n.append((series, i, s, trial))
    return n


def get(s, query, dest):
    key = hashlib.sha256(query.encode()).hexdigest()[:20]
    cache = dest / (key + ".json")
    if not cache.exists():
        url = (
            "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
            + quote(query, safe="")
            + "/property/Title,InChIKey,SMILES/JSON"
        )
        r = s.get(url, timeout=(15, 60))
        time.sleep(0.32)
        if r.status_code in (400, 404):
            data = {"error": r.status_code}
        else:
            r.raise_for_status()
            data = r.json()
        cache.write_text(json.dumps(data))
    return json.loads(cache.read_text()).get("PropertyTable", {}).get("Properties", [])


def parent(x):
    mol = Chem.MolFromSmiles(x)
    if mol is None:
        raise ValueError("Unknown parent")
    mol = standard.Uncharger().uncharge(standard.FragmentParent(mol))
    Chem.SanitizeMol(mol)
    return Chem.MolToSmiles(mol), Chem.MolToInchiKey(mol)


def sources(folder, work):
    session = requests.Session()
    session.mount(
        "https://",
        HTTPAdapter(
            max_retries=Retry(
                total=4, backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504)
            )
        ),
    )
    dest = work / "formation_compounds"
    dest.mkdir(parents=True, exist_ok=True)
    rows = []
    for series, i, name, query in labels(folder):
        row = {"series": series, "number": i, "name": name, "query": query}
        hit = get(session, query, dest)
        row["matches"] = len(hit)
        if name == "Y-27632 2HCl":
            hit = [h for h in hit if h["CID"] == 9901617]
            assert len(hit) == 1
        if len(hit) == 1:
            item = hit[0]
            smiles, k = parent(item["SMILES"])
            row.update(
                {
                    "cid": str(item["CID"]),
                    "title": item["Title"],
                    "original": item["InChIKey"],
                    "parent": smiles,
                    "key": k,
                }
            )
        rows.append(row)
        if len(rows) % 10 == 0:
            print("Resolved", len(rows), flush=True)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("work", type=Path)
    p.add_argument("--draft", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if args.draft:
        data = sources(args.folder, args.work)
        data.to_csv(args.work / "raw_formation.csv", index=False)
        print(data[data.matches != 1][["name", "matches"]].to_string(index=False))
    else:
        data = sources(args.folder, args.work)
        data["excluded"] = ""
        data.loc[data.key.isna(), "excluded"] = "unresolved parent"
        data.loc[
            (data.series == "epigenetic") & data.number.isin([56, 57]), "excluded"
        ] = "duplicate table label"
        data["in_article"] = (data.series == "epigenetic") & data.number.isin(
            [42, 36, 76, 67, 75, 17, 20, 1, 6, 29]
        )
        out = HERE / "parents.csv"
        if args.write:
            data.to_csv(out, index=False)
        else:
            assert data.to_csv(index=False) == out.read_text()
