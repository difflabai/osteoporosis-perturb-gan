"""Freeze blank-adjusted osteoclast responses before reading the treated arrays."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from generate import batches, snapshot
from score import decode, decoder, identify, unit
from targets import references

BIS = (
    "alendronic acid",
    "risedronic acid",
    "zoledronic acid",
    "ibandronic acid",
    "pamidronic acid",
)
OBS = BIS[:2]
PANEL = json.loads((HERE / "panel.json").read_text())
NAMES = [q["name"] for q in PANEL]
assert NAMES[:5] == list(BIS) and len(set(NAMES)) == 14
assert {q["um"] for q in PANEL} == {"0.1"}


def reversal():
    refs, _ = references()
    d = pd.read_csv(HERE.parent / "current_v17/directions.csv", index_col="gene")
    refs["empirical"] = d.filter(regex=r"-empirical$").mean(axis=1)
    refs["v17"] = d.filter(regex=r"-(22|251)$").mean(axis=1)
    return -pd.DataFrame(refs)


def chemistry():
    generator = rdFingerprintGenerator.GetMorganGenerator(
        radius=2, fpSize=2048, includeChirality=True
    )
    fps = []
    for row in PANEL:
        mol = Chem.MolFromSmiles(row["smiles"])
        assert Chem.MolToInchiKey(mol) == row["inchikey"]
        fps.append(generator.GetFingerprint(mol))
    df = pd.DataFrame({"name": NAMES, "class_member": [name in BIS for name in NAMES]})
    for i, name in enumerate(OBS):
        df[name] = DataStructs.BulkTanimotoSimilarity(fps[i], fps)
    return df


@torch.inference_mode()
def predictions():
    torch.set_num_threads(1)
    sd = snapshot()
    net = decoder(sd)
    files = set()
    vectors = []
    records = []
    by_profile = {}
    for filename, cfg, _, base in batches(HERE, sd):
        files.add(filename)
        batch = json.loads((HERE / "draws" / filename).read_text())
        assert batch["config"] == cfg
        profile, seed = cfg["profile"], cfg["seed"]
        stage = by_profile.setdefault(profile, {}).setdefault(seed, {})
        vec = {}
        for key, row in zip(cfg["keys"], batch["rows"], strict=True):
            residual, n, k = decode(row, base, net)
            assert n >= k >= 0 and key not in vec
            assert (
                0 <= row["tokens"] <= 320 and (row["tokens"] == 320) == row["truncated"]
            )
            tokens = row["text"].split()
            if row["truncated"] and tokens and not row["text"][-1].isspace():
                tokens.pop()
            plus = sum(
                w.startswith("+") and w[1:].upper() in base.index for w in tokens
            )
            vec[key] = residual
            records.append(
                {
                    "profile": profile,
                    "seed": seed,
                    "exposure": key,
                    "tokens": row["tokens"],
                    "capped": row["truncated"],
                    "recognized": n,
                    "up": plus,
                    "down": n - plus,
                    "distinct": k,
                }
            )
        blank = (vec.pop("blank1") + vec.pop("blank2")) / 2
        for key, raw in vec.items():
            stage[key] = raw - blank
        assert len(stage) == 14
        matrix = pd.DataFrame(
            {name: stage[name + "@0.1"] for name in NAMES}, index=base.index
        )
        vectors.append(matrix)
    assert len(files) == len(vectors) == 6 and files == {
        p.name for p in (HERE / "draws").glob("*.json")
    }
    assert all(d.index.equals(vectors[0].index) for d in vectors)
    prediction = sum(vectors) / len(vectors)
    repeat = identify(by_profile)
    dec = pd.DataFrame(records)
    assert len(repeat) == 84 and len(dec) == 96
    refs = reversal().reindex(prediction.index).fillna(0.0)
    aggregate = []
    for name in NAMES:
        draws = np.stack([v[name].to_numpy() for v in vectors])
        pairwise = np.stack(list(map(unit, draws)))
        selected = repeat[repeat.exposure.eq(name + "@0.1")]
        aggregate.append(
            {
                "name": name,
                "class_member": name in BIS,
                "retrieved": selected.correct.sum(),
                "mean_pair_cosine": (pairwise @ pairwise.T)[
                    np.tril_indices(len(draws), k=-1)
                ].mean(),
                **{
                    key: unit(prediction[name].to_numpy()) @ unit(refs[key].to_numpy())
                    for key in refs
                },
            }
        )
    return {
        "projections": pd.DataFrame(aggregate),
        "coverage": dec,
        "retrieval": repeat,
        "chemistry": chemistry(),
        "predicted": prediction.rename_axis("gene").reset_index(),
    }


def save(tables, write):
    for name, df in tables.items():
        path = HERE / (name + (".csv.gz" if name == "predicted" else ".csv"))
        if write:
            options = {"method": "gzip", "mtime": 0} if path.suffix == ".gz" else None
            df.to_csv(path, index=False, float_format="%.12g", compression=options)
        else:
            pd.testing.assert_frame_equal(
                df, pd.read_csv(path), check_dtype=False, rtol=1e-6, atol=1e-10
            )
        print(name, len(df))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    save(predictions(), args.write)
