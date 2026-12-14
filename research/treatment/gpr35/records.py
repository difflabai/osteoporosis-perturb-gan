"""Download the ChEMBL 37 GPR35 table, keeping reserved activity columns out of feature construction."""

import argparse
import functools
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from rdkit import Chem, rdBase
from rdkit.Chem.MolStandardize import rdMolStandardize

HERE = Path(__file__).resolve().parent
TARGET = "CHEMBL1293267"
ASSAY = "CHEMBL5209835"
ENDPOINT = "%Max (Mean)"
FIELDS = "activity_id,assay_chembl_id,assay_description,assay_type,assay_variant_accession,document_chembl_id,document_year,molecule_chembl_id,parent_molecule_chembl_id,molecule_pref_name,canonical_smiles,standard_type,standard_relation,standard_value,standard_units,standard_flag,data_validity_comment,potential_duplicate,activity_comment,bao_label,target_chembl_id,pchembl_value"
EXPECTED = "c56e4f06d7cd5bcb3c33420fa22ac0e0341fa75d5bbe9aa417afae7a692a98f2"


def fetch(path):
    if path.exists():
        raise FileExistsError(str(path))
    url = "https://www.ebi.ac.uk/chembl/api/data/"
    if (
        requests.get(url + "status.json", timeout=60).json()["chembl_db_version"]
        != "ChEMBL_37"
    ):
        raise ValueError("Requires ChEMBL 37")
    rows = []
    while True:
        page = requests.get(
            url + "activity.json",
            params={
                "target_chembl_id": TARGET,
                "only": FIELDS,
                "limit": 500,
                "offset": len(rows),
            },
            timeout=120,
        )
        page.raise_for_status()
        bundle = page.json()
        rows.extend(bundle["activities"])
        if not bundle["page_meta"]["next"]:
            break
    assert len(rows) == 2742 and len(rows) == bundle["page_meta"]["total_count"]
    path.write_text(json.dumps(rows))


def source(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != EXPECTED:
        # Service metadata and field order can vary. The membership and inputs below
        # are additionally verified against the saved tables.
        print(
            "Raw API bytes differ. Verify all eligibility, training, and endpoint tables."
        )
    result = pd.DataFrame(json.loads(raw))
    if not (
        len(result) == 2742
        and result.activity_id.is_unique
        and result.target_chembl_id.eq(TARGET).all()
    ):
        raise ValueError("Expected the complete human GPR35 table")
    return result


@functools.cache
def standardize(smiles):
    """Choose the organic parent, neutralize if possible, group isomers for splitting."""
    if not isinstance(smiles, str) or not smiles:
        return None, None
    with rdBase.BlockLogs():
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None, None
        try:
            mol = rdMolStandardize.FragmentParent(mol)
            mol = rdMolStandardize.Uncharger().uncharge(mol)
            Chem.SanitizeMol(mol)
            key = Chem.MolToInchiKey(mol)[:14]
            if len(key) != 14:
                return None, None
            return key, Chem.MolToSmiles(mol, isomericSmiles=True)
        except (ValueError, RuntimeError):
            # A marketed entry can parse but fail chemical validation after neutralization.
            return None, None


def structures(frame, column):
    table = frame.copy()
    table[["key", "parent"]] = pd.DataFrame(
        table[column].map(standardize).tolist(), index=table.index
    )
    return table


def registry(path):
    frame = source(path)
    ids = frame[
        [
            "activity_id",
            "assay_chembl_id",
            "assay_description",
            "assay_variant_accession",
            "document_year",
            "document_chembl_id",
            "molecule_chembl_id",
            "molecule_pref_name",
            "canonical_smiles",
            "standard_type",
            "standard_units",
            "potential_duplicate",
            "data_validity_comment",
        ]
    ].copy()
    ids = structures(ids, "canonical_smiles")
    ids["name"] = ids.molecule_pref_name.fillna(ids.molecule_chembl_id)
    ids["split"] = "other"
    ec = (
        ids.standard_type.eq("EC50")
        & ids.standard_units.eq("nM")
        & ids.assay_description.str.startswith("Agonist activity at")
        & ids.assay_variant_accession.isna()
    )
    ids.loc[ec & ids.document_year.le(2020), "split"] = "training"
    ids.loc[ec & ids.document_year.between(2021, 2024), "split"] = "dose"
    ids.loc[
        ids.assay_chembl_id.eq(ASSAY)
        & ids.standard_type.eq(ENDPOINT)
        & ids.standard_units.eq("%"),
        "split",
    ] = "library"
    assert ids.split.eq("library").sum() == 445
    ids.loc[
        ids.assay_chembl_id.eq("CHEMBL5442716")
        & ids.standard_type.eq("EC50")
        & ids.standard_units.eq("nM")
        & ids.assay_variant_accession.isna(),
        "split",
    ] = "dose"
    ids["status"] = np.select(
        [
            ids.split.eq("other"),
            ids.key.isna(),
            ids.data_validity_comment.notna(),
            ids.potential_duplicate.eq(1),
        ],
        ["other assay", "structure", "validity", "duplicate"],
        default="eligible",
    )
    # Hold out every training connectivity, including records with nonquantitative labels.
    seen = set(ids.loc[ids.split.eq("training"), "key"].dropna())
    prior = (
        ids.split.isin(["library", "dose"])
        & ids.status.eq("eligible")
        & ids.key.isin(seen)
    )
    ids.loc[prior, "status"] = "prior structure"
    return ids.sort_values("activity_id").reset_index(drop=True)


def outcomes(path, meta, split):
    selected = meta[meta.status.eq("eligible") & meta.split.eq(split)]
    raw = source(path).set_index("activity_id")
    data = selected.join(
        raw[["standard_value", "standard_relation"]],
        on="activity_id",
        validate="one_to_one",
    )
    data["value"] = pd.to_numeric(data["standard_value"], errors="raise")
    return data


def compound_rows(records):
    return (
        records.sort_values(["key", "parent", "name", "activity_id"])
        .drop_duplicates("key")[["key", "parent", "name", "molecule_chembl_id"]]
        .reset_index(drop=True)
    )


def training(path, meta):
    raw = outcomes(path, meta, "training")
    raw = raw[raw.standard_relation.isin(["=", ">"]) & raw.value.gt(0)].copy()
    raw["potency"] = 9 - np.log10(raw.value)
    by = raw.groupby("key")
    stats = by.potency.median().rename("pEC50").to_frame()
    stats["records"] = by.size()
    stats["exact"] = raw.standard_relation.eq("=").groupby(raw.key).sum()
    stats["anchor"] = stats.pEC50.ge(6) & stats.exact.ge(1)
    return compound_rows(raw).join(stats, on="key", validate="one_to_one")


def library(meta):
    all_drugs = pd.read_csv(
        HERE.parents[2] / "results/catalog_screen/library.csv", keep_default_na=False
    )
    assert len(all_drugs) == 2265 and all_drugs.id.is_unique
    data = structures(all_drugs, "smiles")
    data["measured"] = data.key.isin(set(meta.key.dropna()))
    data["exclusion"] = np.select(
        [data.key.isna(), ~data.fda_listed, data.withdrawn, data.measured],
        ["structure", "not US listed", "withdrawn", "previous GPR35 record"],
        default="eligible",
    )
    data = data.sort_values(["exclusion", "id"]).rename(
        columns={"source_id": "molecule_chembl_id"}
    )
    assert data[data.exclusion.eq("eligible")].key.notna().all()
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    a = ap.parse_args()
    fetch(a.file)
    source(a.file)
