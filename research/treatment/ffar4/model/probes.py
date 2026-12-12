"""Resolve probe identities and freeze both eight-exposure panels from PubChem."""

import argparse
import gzip
import json
from pathlib import Path

import pandas as pd
import requests
from rdkit import Chem

HERE = Path(__file__).resolve().parent
OSTEO = HERE.parents[1]
TUG = ("0.001", "0.01", "10")
ACY = ("0.1", "1", "10")
ASSAY = ["TUG-891", "4-CMTB", "DL-175", "zaprinast"]
SEED = (61, 127, 293)
IDENTITIES = {
    "osteoclast": [
        ("TUG-891", "TUG-891", 57522038, "LPGBXHWIQNZEJB", TUG),
        ("TUG-1197", "TUG-1197", 86280676, "LDMHZAQFLWCKDT", ("10",)),
        ("TUG-905", "TUG-905", 60195125, "ODIHLEYTPVYAPY", ("10",)),
        ("4-CMTB", "4-CMTB", 4307629, "AZYDQCGCBQYFSE", ("10",)),
        ("DL-175", "DL-175", 154578239, "FXOVKEUUTXBOJZ", ("10",)),
        ("zaprinast", "Zaprinast", 135399235, "REZGGXNDEMKIQB", ("10",)),
    ],
    "basal": [
        ("ACY-1083", "91844718", 91844718, "MRWCVKLVSWYIFO", ACY),
        ("compound 21", "135320993", 135320993, "RJVSECRBBVXPCQ", ACY),
        ("quercetin", "5280343", 5280343, "REFJWTPEDVJJIY", ("1",)),
        ("triciribine", "65399", 65399, "HOGVTUZUJGHKPL", ("0.5",)),
    ],
}
GENES = {
    "osteoclast": [
        "FFAR4",
        "FFAR1",
        "FFAR2",
        "GPR84",
        "GPR35",
        "CTSK",
        "ACP5",
        "NFATC1",
    ],
    "basal": ["HDAC6", "HDAC5", "HDAC1", "TUBA1B", "ELF3", "FOXJ1", "MUC5AC", "CFTR"],
}


def destination(lung, task):
    return HERE if task == "osteoclast" else lung / "research/treatment/hdac6/model"


def save(folder, name, frame, write):
    f = folder / name
    encoded = frame.to_csv(index=False, float_format="%.10g").encode()
    if write:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(
            gzip.compress(encoded, mtime=0) if name.endswith(".gz") else encoded
        )
    else:
        b = f.read_bytes()
        assert (gzip.decompress(b) if name.endswith(".gz") else b) == encoded, f


def make(cache, task):
    rows = []
    for name, source, cid, key, doses in IDENTITIES[task]:
        path = cache / (source + ".json")
        if not path.exists():
            option = "cid" if source.isdigit() else "name"
            url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/{option}/{source}/property/Title,InChIKey,SMILES,MolecularWeight/JSON"
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            cache.mkdir(exist_ok=True, parents=True)
            path.write_bytes(r.content)
        (item,) = json.loads(path.read_text())["PropertyTable"]["Properties"]
        identity = item["InChIKey"]
        assert int(item["CID"]) == cid and identity[:14] == key
        m = Chem.MolFromSmiles(item["SMILES"])
        assert m is not None and identity == Chem.MolToInchiKey(m)
        for d in doses:
            rows.append(
                {
                    "name": name,
                    "source": "CID" + str(cid),
                    "inchikey": identity,
                    "smiles": item["SMILES"],
                    "um": d,
                }
            )
    out = pd.DataFrame(rows)
    assert len(out) == 8 and not out.duplicated(["name", "um"]).any()
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("lung", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for task in IDENTITIES:
        f = make(a.cache, task)
        print(f[["name", "source", "um"]].to_string(index=False))
        save(destination(a.lung, task), "panel.csv", f, a.write)
