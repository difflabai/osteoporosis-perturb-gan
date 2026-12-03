"""Reconcile ChEMBL phase-4 molecules with active FDA Orange Book ingredient labels."""
from collections import defaultdict
import argparse
import hashlib
import json
from pathlib import Path
import re
import time
from urllib.parse import quote
import zipfile

import pandas as pd
import requests

from cohorts import DATA, RESULTS, file_hash

CACHE = DATA / "drug_catalog"
OUT = RESULTS / "catalog_screen"
API = "https://www.ebi.ac.uk/chembl/api/data/"
FDA = "https://download.open.fda.gov/drug/orangebook/drug-orangebook-0001-of-0001.json.zip"
FIELDS = "molecule_chembl_id,pref_name,molecule_type,molecule_hierarchy,molecule_structures,molecule_synonyms,withdrawn_flag,max_phase,first_approval,availability_type"
ACTIVE = {"HUMAN PRESCRIPTION DRUG","HUMAN OTC DRUG"}
COMBINATIONS = {"BICTEGRAVIR SODIUM, LENACAPAVIR SODIUM", "IVACAFTOR, TEZACAFTOR",
                "ELEXACAFTOR, IVACAFTOR, TEZACAFTOR", "ELAGOLIX SODIUM,ESTRADIOL,NORETHINDRONE ACETATE"}


def download(path, url, params=None, allow_missing=False):
    if path.exists():
        return
    for attempt in range(5):
        r = requests.get(url,params=params,timeout=100)
        if r.status_code == 404 and allow_missing:
            body = b'{"PropertyTable":{"Properties":[]}}'
            break
        if r.ok:
            body = r.content
            break
        if r.status_code not in (429,500,502,503,504) or attempt == 4:
            r.raise_for_status()
        time.sleep(2**attempt)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(body)
    tmp.replace(path)


def chembl():
    download(CACHE/"status.json", API+"status.json")
    status = json.loads((CACHE/"status.json").read_text())
    assert status["chembl_db_version"] == "ChEMBL_37"
    rows = {}
    offset = 0
    while True:
        path = CACHE/f"chembl_{offset}.json"
        download(path,API+"molecule.json",dict(max_phase=4,limit=1000,order_by="molecule_chembl_id",only=FIELDS,offset=offset))
        page = json.loads(path.read_text())
        for r in page["molecules"]:
            rows[r["molecule_chembl_id"]] = r
        offset += len(page["molecules"])
        if not page["page_meta"]["next"]:
            break
    assert len(rows) == page["page_meta"]["total_count"] == 4225
    return rows


def parent(r):
    return (r["molecule_hierarchy"] or {}).get("parent_chembl_id") or r["molecule_chembl_id"]


def structure(r):
    return r["molecule_structures"] or {}


def normalize(name):
    # Preserve punctuation carrying stereochemical information such as (+) and (-).
    return " ".join(name.upper().split())


def supplement_parents(rows):
    complete = dict(rows)
    missing = sorted({parent(r) for r in rows.values()}-set(rows))
    for i in range(0,len(missing),25):
        path = CACHE/f"parents_{i}.json"
        download(path,API+"molecule.json",dict(molecule_chembl_id__in=",".join(missing[i:i+25]),only=FIELDS,limit=25))
        for r in json.loads(path.read_text())["molecules"]:
            complete[r["molecule_chembl_id"]] = r
    return complete


def pubchem(name):
    cache = CACHE/("pubchem_"+hashlib.sha256(name.encode()).hexdigest()[:20]+".json")
    if not cache.exists():
        time.sleep(.23)
    url = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"+quote(name,safe="")+"/property/SMILES,InChIKey/JSON"
    download(cache,url,{"name_type":"complete"},allow_missing=True)
    options = json.loads(cache.read_text())["PropertyTable"]["Properties"]
    unique = {r.get("InChIKey"):r for r in options if r.get("InChIKey") and r.get("SMILES") and "*" not in r["SMILES"]}
    return next(iter(unique.values())) if len(unique)==1 else None


def fda():
    download(CACHE/"orange.zip",FDA)
    with zipfile.ZipFile(CACHE/"orange.zip") as z:
        data = json.loads(z.read(z.namelist()[0]))
    assert data["meta"]["last_updated"] == "2026-12-02"
    products = [p for row in data["results"] for p in row["products"] if p["marketing_status"] in ACTIVE]
    labels = sorted({i["name"] for p in products for i in p["active_ingredients"]})
    return products,labels


def us_listings(products, mapped, manifest):
    by_label = mapped.loc[mapped.id.ne("")].groupby("ingredient_label").id.agg(set).to_dict()
    counts, routes = defaultdict(int), defaultdict(set)
    for product in products:
        ids = set().union(*(by_label.get(i["name"], set()) for i in product["active_ingredients"]))
        for key in ids:
            counts[key] += 1
            if product.get("route"):
                routes[key].add(product["route"])
    listed = manifest.loc[manifest.fda_listed, ["id","name","fda_labels"]].copy()
    assert set(counts) == set(listed.id)
    listed["active_product_listings"] = listed.id.map(counts)
    listed["listed_routes"] = listed.id.map(lambda key: " | ".join(sorted(routes[key])))
    listed.to_csv(OUT/"us_listings.csv", index=False)


def assemble(extend=False):
    OUT.mkdir(exist_ok=True,parents=True)
    CACHE.mkdir(exist_ok=True,parents=True)
    rows = chembl()
    complete = supplement_parents(rows)
    products, labels = fda()
    # Build the set before applying withdrawal flags: active FDA listings can independently establish availability.
    candidates, alias, preferred, key_lookup = {},defaultdict(set),defaultdict(set),defaultdict(set)
    origin = {}
    members = defaultdict(list)
    for ident,r in sorted(rows.items(),key=lambda it: (it[0]!=parent(it[1]),it[0])):
        par = complete.get(parent(r),r)
        anchor = par if structure(par).get("canonical_smiles") else r
        st = structure(anchor)
        key = st.get("standard_inchi_key")
        if not (key and st.get("canonical_smiles") and anchor["pref_name"]):
            key = ""
        origin[ident] = key
        if key:
            members[key].append(r)
            candidates.setdefault(key, dict(id=key,name=anchor["pref_name"].lower(),smiles=st["canonical_smiles"],
                source_id=anchor["molecule_chembl_id"],molecule_type=anchor["molecule_type"],
                withdrawn=bool(par["withdrawn_flag"]),fda_labels=set()))
            for item in (st.get("standard_inchi_key"),structure(r).get("standard_inchi_key")):
                if item:
                    key_lookup[item].add(key)
        for obj in [r,par]:
            name = obj["pref_name"]
            if name:
                preferred[normalize(name)].add(key)
            for s in [name,*[a["molecule_synonym"] for a in obj["molecule_synonyms"]]]:
                if s:
                    alias[normalize(s)].add(key)
    for key,records in members.items():
        candidates[key]["withdrawn"] |= all(r["withdrawn_flag"] for r in records)

    cross,cache = [],{}
    def resolve(part):
        if part in cache:
            return cache[part]
        hits = preferred.get(normalize(part)) or alias.get(normalize(part),set())
        if len(hits)==1 and (not extend or "" not in hits):
            key = next(iter(hits))
            result = (key,"ChEMBL name" if key else "ChEMBL identity lacks a named structure")
        else:
            match = pubchem(part)
            if match:
                key = match["InChIKey"]
                same = key_lookup.get(key,set())
                if len(same)==1:
                    key = next(iter(same))
                elif len(same)>1:
                    return "", "ambiguous parent structure"
                candidates.setdefault(key,dict(id=key,name=part.lower(),smiles=match["SMILES"],
                    source_id="CID"+str(match["CID"]),molecule_type="PubChem structure",
                    withdrawn=False,fda_labels=set()))
                result = (key,"PubChem exact name")
            else:
                result = ("","unresolved or ambiguous chemical structure")
        cache[part]=result
        return result

    for label in labels:
        parts = [n.strip() for n in label.split(",")] if label in COMBINATIONS else [label]
        for part in parts:
            key,method = resolve(part)
            if key:
                candidates[key]["fda_labels"].add(label)
            cross.append(dict(ingredient_label=label,component=part,id=key,mapping=method))
    native = dict(origin)
    if extend:
        for ident,r in sorted(rows.items()):
            if origin[ident] or r["withdrawn_flag"]:
                continue
            par = complete.get(parent(r),r)
            for name in dict.fromkeys([par["pref_name"],r["pref_name"]]):
                if name:
                    key,_ = resolve(name.upper())
                    if key:
                        origin[ident] = key
                        break
    retained = []
    for c in candidates.values():
        if c["fda_labels"] or not c["withdrawn"]:
            retained.append({**c, "fda_listed":bool(c["fda_labels"]), "fda_labels":" | ".join(sorted(c["fda_labels"]))})
    manifest = pd.DataFrame(retained).sort_values("id")
    keys = set(manifest.id)
    audit = [dict(chembl_id=i,name=r["pref_name"],parent_id=parent(r),id=origin[i],
                  representation=("ChEMBL" if native[i] else "PubChem/name reconciliation" if origin[i] else ""),
                  disposition=("included" if origin[i] in keys else "withdrawn with no matched US listing"
                               if origin[i] else "no named defined structure")) for i,r in sorted(rows.items())]
    filename = "library.csv" if extend else "catalog.csv"
    manifest.to_csv(OUT/filename,index=False)
    if extend:
        initial = pd.read_csv(OUT/"catalog.csv",keep_default_na=False).set_index("id")
        check = manifest.set_index("id").loc[initial.index]
        assert check.name.equals(initial.name) and check.smiles.equals(initial.smiles)
        manifest[~manifest.id.isin(initial.index)].to_csv(OUT/"additional.csv",index=False)
    pd.DataFrame(audit).to_csv(OUT/("chembl_final.csv" if extend else "chembl_coverage.csv"),index=False)
    mapped = pd.DataFrame(cross)
    mapped.to_csv(OUT/("fda_final.csv" if extend else "fda_coverage.csv"),index=False)
    if extend:
        us_listings(products, mapped, manifest)
    count = dict(chembl_phase4_records=len(rows), chembl_dispositions=pd.Series([r["disposition"] for r in audit]).value_counts().to_dict(),
                 orange_book_active_products=len(products), orange_book_active_ingredient_labels=len(labels),
                 fda_labels_fully_mapped=int(mapped.assign(ok=mapped.id.ne("")).groupby("ingredient_label").ok.all().sum()),
                 unique_search_structures=len(manifest), with_active_us_label=int(manifest.fda_listed.sum()),
                 catalog_sha256=file_hash(OUT/filename),chembl_release="ChEMBL_37",orange_book_last_updated="2026-12-02")
    (OUT/("library_coverage.json" if extend else "coverage.json")).write_text(json.dumps(count,indent=2)+"\n")
    (OUT/"source_hashes.json").write_text(json.dumps({p.name:file_hash(p) for p in sorted(CACHE.iterdir()) if p.is_file()},indent=2)+"\n")
    print(json.dumps(count,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extend",action="store_true",help="Resolve additional FDA and ChEMBL records using exact-name PubChem structures")
    assemble(parser.parse_args().extend)
