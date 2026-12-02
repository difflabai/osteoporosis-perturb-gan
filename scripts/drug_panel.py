"""Resolve the protocol's fixed compounds to PubChem structures."""
import csv
from pathlib import Path
from urllib.parse import quote

from requests import Session
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[1]
CONTROLS = ["alendronic acid", "zoledronic acid", "raloxifene"]
CANDIDATES = ["metformin", "simvastatin", "pravastatin", "amlodipine", "losartan",
              "telmisartan", "propranolol", "hydrochlorothiazide", "atorvastatin",
              "pioglitazone", "omeprazole"]


def main():
    session = Session()
    session.mount("https://", HTTPAdapter(max_retries=Retry(
        total=4, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])))
    rows = []
    for name in CONTROLS + CANDIDATES:
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{quote(name)}/property/SMILES,Title/JSON"
        response = session.get(url, timeout=30)
        response.raise_for_status()
        item, = response.json()["PropertyTable"]["Properties"]
        rows.append(dict(name=name, role="established" if name in CONTROLS else "exploratory",
                         cid=item["CID"], smiles=item["SMILES"], pubchem_title=item["Title"], source=url))
    path = ROOT / "protocols" / "drugs.csv"
    with path.with_suffix(".tmp").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    path.with_suffix(".tmp").replace(path)


if __name__ == "__main__":
    main()
