"""Connect the public CIDs to full parent structures without using effect sizes."""

import argparse
import hashlib
import os
from pathlib import Path

import numpy as np
import pandas as pd

from common import DATA, DRUGS, ROOT, digest, hashes, rankable, read, save
from get_keys import companion

FILES = {
    "extra.csv": "c77c3a74d7c563ea123ef00df993d3dcdc26407b607da47ac424bf0919a5601c",
    DRUGS: "c7996c8e55710adf12252c6ddf9083907008ee2c1f57d6c070443f49239e30d0",
    "keys.csv": "19ccca0be4811911a1c3ad98b575d3e76b64bbfa393967ec813d5f859d1294da",
    "vckeys.csv": "d9efbd04cacab53eeb29131cf161a4d3ed0a3c69b5d35dd09deec036a2e20e16",
    "vc1.h5ad": "5b31cc030e037e89b586403a0d45da80a36f0ba60837e93f782f1c2638f2b227",
    "vc2.h5ad": "edb8bea064daa0f34b94f029be82d1bd2fcce6cae16c7655e313f97e75a36f69",
}


def enroll(keys):
    a = read(ROOT / "growth_transfer/families.csv")[
        ["key", "name", "inchikey", "family", "role"]
    ]
    b = read(ROOT / "extended/enrolled.csv")
    b = b[b.group.isin(["original", "added"])].set_index("key")
    q = keys.merge(a, how="left", validate="m:1", on="inchikey")
    q["group"] = q.key.map(b.group)
    q.loc[q.role.isin(["listed", "no features"]) & q.group.isna(), "group"] = "outside"
    q.loc[q.role == "development", "group"] = "training"
    pool = q.loc[q.role.eq("development"), "family"]
    order = sorted(
        pool.unique(),
        key=lambda k: hashlib.sha256(("reframe17|" + k).encode()).hexdigest(),
    )
    q["order"] = (
        q.family.map(dict(zip(order, range(len(order)), strict=True)))
        .fillna(-1)
        .astype(int)
    )
    q["fold"] = np.where(q.order >= 0, q.order % 5, -1)
    n = q.groupby("inchikey").CID.transform("size")
    return q.assign(ids=n).sort_values("CID")


def more(keys):
    x = companion(DATA)
    x = x[~x.is_control]
    stocks = x[["run", "pubchem_cid", "perturbagen"]].drop_duplicates()
    s = stocks.dropna().rename(columns={"pubchem_cid": "CID"}).copy()
    s.CID = s.CID.astype(int)
    if len(s) != 3760 or len(stocks) != 3770 or not s.CID.is_unique:
        raise ValueError("Different VCPI metadata")
    q = s.merge(keys, on="CID", how="left", validate="1:1")
    if q.inchikey.isna().any():
        raise ValueError("Missing key")
    path = Path(os.environ["TARGETS"]) / "drug_molecule" / "00000000.parquet"
    if (
        digest(path)
        != "be65749aa1dbcc68d0930f8ac18126cec5c2bc2c0f232f11e8530dad4ba0585c"
    ):
        raise ValueError("Different structure catalog")
    t = pd.read_parquet(path, columns=["id", "inchiKey", "name", "parentId"]).rename(
        columns={"inchiKey": "inchikey"}
    )
    a = read(ROOT / "growth_transfer/families.csv")[["inchikey", "key", "name"]]
    u = q.merge(t, on="inchikey", validate="1:m").merge(
        a[["key", "name"]],
        left_on="parentId",
        right_on="key",
        how="left",
        suffixes=("_stock", ""),
    )
    u.loc[u.key.isna() & u.id.isin(a.key), "key"] = u.id
    u["name"] = u.key.map(a.set_index("key").name)
    u["exact"] = u.key.isin(a.key) & u.inchikey.eq(
        u.key.map(a.set_index("key").inchikey)
    )
    if set(q.inchikey) & set(a.inchikey) != set(u[u.exact].inchikey):
        raise ValueError("Unknown identity")
    return u.sort_values("CID")


def main(check):
    hashes(FILES)
    d = pd.read_parquet(DATA / DRUGS, columns=["cid", "label"])
    x = read(DATA / "keys.csv")
    d["CID"] = d.cid.astype(int)
    if len(d) != 11642 or set(d.CID) != set(x.CID) or not d.label.is_unique:
        raise ValueError("Ambiguous source")
    allids = pd.concat([x, read(DATA / "vckeys.csv")], ignore_index=True).rename(
        columns={"InChIKey": "inchikey"}
    )
    if (
        not allids.CID.is_unique
        or not allids.inchikey.str.fullmatch("[A-Z]{14}-[A-Z]{10}-[A-Z]").all()
    ):
        raise ValueError("Bad key")
    other = read(DATA / "extra.csv").rename(columns={"InChIKey": "inchikey"})
    cohort = pd.concat([allids[allids.CID.isin(x.CID)], other], ignore_index=True)
    cohort["metadata"] = cohort.CID.isin(x.CID)
    save("identities.csv", enroll(cohort), check)
    save("more_levels.csv", more(allids), check)
    r = rankable()
    print(
        r.groupby("group").size().to_dict(),
        r[r.fold >= 0].family.nunique(),
        "development families",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    main(p.parse_args().check)
