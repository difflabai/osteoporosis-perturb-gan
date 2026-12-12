"""Lock organic parents normalized by PubChem CID and full InChIKey."""

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
import requests
from rdkit import Chem

HERE = Path(__file__).resolve().parent
PROBES = HERE.parents[1] / "ffar4/model"
sys.path.insert(0, str(PROBES))
from probes import save

PARENTS = [
    ("alendronic acid", 2088, "OGSPWJRAVKPPFI-UHFFFAOYSA-N"),
    ("arzoxifene", 179337, "MCGDSOGUHLTADD-UHFFFAOYSA-N"),
    ("bazedoxifene", 154257, "UCJGJABZCDBEDK-UHFFFAOYSA-N"),
    ("clodronic acid", 25419, "ACSIXWWBWUQEHA-UHFFFAOYSA-N"),
    ("etidronic acid", 3305, "DBVJJBKOTRCVKF-UHFFFAOYSA-N"),
    ("ibandronic acid", 60852, "MPBVHIBUJCELCL-UHFFFAOYSA-N"),
    ("lasofoxifene", 216416, "GXESHMAMLJKROZ-IAPPQJPRSA-N"),
    ("odanacatib", 10152654, "FWIVDMJALNEADT-SFTDATJTSA-N"),
    ("raloxifene", 5035, "GZUITABIAKMVPG-UHFFFAOYSA-N"),
    ("risedronic acid", 5245, "IIDJRNMFWXDHID-UHFFFAOYSA-N"),
    ("tiludronic acid", 60937, "DKJJVAGXPKPDRL-UHFFFAOYSA-N"),
    ("zoledronic acid", 68740, "XRASPMIURGNCCH-UHFFFAOYSA-N"),
]


def load_panel(folder):
    rows = []
    for name, cid, key in PARENTS:
        f = folder / (name + ".json")
        if not f.exists():
            url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{name}/property/SMILES,InChIKey,Title/JSON"
            r = requests.get(url, timeout=20)
            r.raise_for_status()
            folder.mkdir(parents=True, exist_ok=True)
            f.write_bytes(r.content)
        item = json.loads(f.read_bytes())["PropertyTable"]["Properties"][0]
        mol = Chem.MolFromSmiles(item["SMILES"])
        if (
            item["CID"] != cid
            or item["InChIKey"] != key
            or mol is None
            or Chem.MolToInchiKey(mol) != key
            or len(Chem.GetMolFrags(mol)) != 1
            or Chem.GetFormalCharge(mol) != 0
        ):
            raise ValueError(name)
        rows.append(
            {
                "name": name,
                "cid": cid,
                "key": key,
                "smiles": Chem.MolToSmiles(mol),
                "um": "0.1",
            }
        )
    frame = pd.DataFrame(rows)
    if len(frame) != 12 or frame.key.nunique() != 12:
        raise ValueError("Panel size")
    return frame


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    save(HERE, "panel.csv", load_panel(a.cache), a.write)
