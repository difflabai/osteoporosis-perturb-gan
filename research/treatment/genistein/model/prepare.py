"""Seal array controls, chemical identifiers, model references and parent assay replay."""

import argparse
import csv
import gzip
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs

HERE = Path(__file__).resolve().parent
BONE = HERE.parents[1]
GEO = "GSE71717_series_matrix.txt.gz"
GPL = "GPL570.annot.gz"
FILES = {
    GEO: "93c2df0dbb3a42f271a90042a51ed3e6795aa794d40f631243f9a17f1066d024",
    GPL: "d7cd44352127b1e34f3a720ebea86093ef255a38f1612a85a2962b71bde8f394",
    "network.npz": "0782dff74c917d5c78954378f7dd5eaa80399030b0c0c09202f195cf3dec9c7e",
    "held_out_predictions.csv": "4425657576e307da4b256f9077867e1cd04a426f450e1d592f36764525793938",
}
MEASURED = ["0.00001", "0.001", "0.1", "10"]
SHARED = ["0.01", "0.05", "1", "5"]
LEVELS = {
    "Control": ("0", "Vehicle Control"),
    "VeryLowDose": ("0.00001", "10 pM Genistein"),
    "LowDose": ("0.001", "1 nM Genistein"),
    "HighDose": ("0.1", "100 nM Genistein"),
    "VeryHighDose": ("10", "10 uM Genistein"),
}
PAIR = {
    "neuron": [("saracatinib", "0.01"), ("atorvastatin", "0.0202")],
    "basal": [("quercetin", "1"), ("triciribine", "0.5")],
    "osteoclast": [("raloxifene", "0.029"), ("zoledronic acid", "0.173")],
}


def verify(file):
    result = hashlib.sha256(file.read_bytes()).hexdigest()
    if file.name in FILES and result != FILES[file.name]:
        raise ValueError(f"Unexpected input {file.name}")
    return result


def save(name, df, write):
    file = HERE / name
    text = df.to_csv(index=False, float_format="%.10g").encode()
    compressed = file.suffix == ".gz"
    if write:
        file.parent.mkdir(exist_ok=True, parents=True)
        file.write_bytes(gzip.compress(text, mtime=0) if compressed else text)
    else:
        data = file.read_bytes()
        assert (gzip.decompress(data) if compressed else data) == text, file


def variables(array):
    """Read series labels and headers only. Return the order of the dose and time cells."""
    verify(array)
    labels = None
    with gzip.open(array, "rt") as f:
        for line in f:
            if line.startswith("!series_matrix_table_begin"):
                header = next(csv.reader([next(f)], delimiter="\t"))
                break
            if line.startswith("!Sample_"):
                k, *vals = next(csv.reader([line], delimiter="\t"))
                if k == "!Sample_title":
                    titles = vals
                if k == "!Sample_characteristics_ch1" and vals[0].startswith(
                    "treatment:"
                ):
                    labels = vals
                if k == "!Sample_geo_accession":
                    ids = vals
                if k == "!Sample_platform_id":
                    assert set(vals) == {"GPL570"}
    assert labels and header == ["ID_REF", *ids] and len(set(ids)) == 60
    rows = []
    for col, (gsm, t, drug) in enumerate(
        zip(ids, titles, labels, strict=True), start=1
    ):
        group, hour, rep = t.split()
        um, expected = LEVELS[group]
        assert drug == "treatment: " + expected
        rows.append(
            {
                "col": col,
                "accession": gsm,
                "um": um,
                "h": int(hour[:-1]),
                "rep": int(rep[3:]),
            }
        )
    x = pd.DataFrame(rows)
    assert set(x.h) == {8, 24, 48} and set(x.rep) == {1, 2, 3, 4} and len(x) == 60
    assert not x.duplicated(["h", "rep", "um"]).any()
    return x


def mapping(annot):
    verify(annot)
    pairs = {}
    with gzip.open(annot, "rt", encoding="latin-1") as f:
        for line in f:
            if line.startswith("!platform_table_begin"):
                break
        assert next(f).split("\t")[2] == "Gene symbol"
        for line in f:
            if line.startswith("!platform_table_end"):
                break
            fields = line.split("\t")
            genes = {
                g.strip().upper()
                for g in fields[2].split("///")
                if g.strip() not in {"", "---"}
            }
            if len(genes) == 1:
                assert fields[0] not in pairs
                pairs[fields[0]] = next(iter(genes))
    assert len(pairs) > 30000
    return pd.Series(pairs, name="gene")


def expression(array, selected, genes):
    """Parse only explicitly selected columns. The pre-inference caller specifies controls."""
    idx = selected.col.tolist()
    lines = []
    with gzip.open(array, "rt") as f:
        for line in f:
            if line.startswith("!series_matrix_table_begin"):
                break
        for line in f:
            if line.startswith("!series_matrix_table_end"):
                break
            fields = line.rstrip("\r\n").split("\t")
            assert len(fields) == 61
            lines.append("\t".join(fields[i] for i in [0, *idx]))
    a = pd.read_csv(io.StringIO("\n".join(lines)), sep="\t", index_col=0)
    assert list(a.columns) == selected.accession.tolist()
    assert a.index.is_unique and np.isfinite(a.values).all() and a.values.min() >= 0
    assert set(genes.index) <= set(a.index)
    return np.log2(1 + a.loc[genes.index]).groupby(genes).mean()


def prompt(folder, platform, air):
    meta = variables(folder / GEO)
    keep = meta[(meta.um == "0") & (meta.h == 24)]
    assert len(keep) == 4
    genes = expression(folder / GEO, keep, mapping(platform / GPL)).mean(axis=1)
    reference = pd.read_csv(air / "profiles.csv.gz", index_col="gene").mean(axis=1)
    common = genes.index.intersection(reference.index).sort_values()
    order = genes.loc[common].sort_values(ascending=False, kind="stable").index
    out = pd.Series(np.sort(reference.loc[common].values)[::-1], index=order).reindex(
        common
    )
    assert out.index.is_unique and len(out) > 10000 and (out > 0).sum() >= 1000
    return out.rename("ishikawa").rename_axis("gene").reset_index(), meta


def panel(air, brain):
    records = []
    for f in [
        BONE / "exposure/panel.json",
        brain / "current_v17/panel.json",
        air / "basal/panel.json",
    ]:
        records.extend(json.loads(f.read_text()))
    lib = pd.read_csv(air / "airway/registry.csv").set_index("name")
    records.append({"name": "triciribine", **lib.loc["Triciribine"].to_dict()})
    records.append(
        {
            "name": "daidzein",
            "source": "CID5281708",
            "smiles": "C1=CC(=CC=C1C2=COC3=C(C2=O)C=CC(=C3)O)O",
            "inchikey": "ZQSIJRDFPHDXIC-UHFFFAOYSA-N",
        }
    )
    bank = {}
    for item in records:
        row = {k: item[k] for k in ["name", "source", "inchikey", "smiles"]}
        name = row["name"]
        assert row == bank.setdefault(name, row)
    common = [("genistein", u) for u in SHARED] + [
        ("daidzein", "0.05"),
        ("daidzein", "5"),
    ]
    panels = {"assay": [("genistein", u) for u in sorted(SHARED + MEASURED, key=float)]}
    for disease, controls in PAIR.items():
        panels[disease] = [*common, *controls]
    result = []
    for study, pairs in panels.items():
        assert len(set(pairs)) == 8
        for name, u in pairs:
            info = bank[name]
            assert (
                Chem.MolToInchiKey(Chem.MolFromSmiles(info["smiles"]))
                == info["inchikey"]
            )
            result.append({"project": study, **info, "um": u})
    return pd.DataFrame(result)


def assay(root, p):
    """Hold exact training parents out of both the neural and local structure predictions."""
    sys.path.insert(0, str(root))
    from predict import FINGERPRINT, HEADS, margin, parent_structure, predict

    inputs = root / "results"
    for f in ["held_out_predictions.csv", "network.npz"]:
        verify(inputs / f)
    training = pd.read_csv(inputs / "held_out_predictions.csv").set_index(
        "parent", verify_integrity=True
    )

    def fp(s):
        return FINGERPRINT.GetFingerprint(Chem.MolFromSmiles(s))

    fps = [fp(s) for s in training.index]
    rows = []
    for r in p.drop_duplicates("inchikey").itertuples():
        parent = parent_structure(r.smiles)
        held = parent in training.index
        use = np.ones(len(training), dtype=bool)
        if held:
            d = training.loc[parent]
            use = training.fold.to_numpy() != d.fold
            pred = np.array([[d["network_" + k] for k in HEADS]])
            np.testing.assert_allclose(margin(pred)[0], d.network, atol=1e-6)
        else:
            pred = predict(inputs / "network.npz", [parent])
        sims = np.array(DataStructs.BulkTanimotoSimilarity(fp(parent), fps))
        top = np.argsort(-np.where(use, sims, -1), kind="stable")[:3]
        assert use[top].all() and parent not in training.index[top]
        neighbor = training.iloc[top][list(HEADS)].values.mean(axis=0, keepdims=True)
        rows.append(
            {
                "name": r.name,
                "source": r.source,
                "parent": parent,
                "evaluation": "held_fold" if held else "unseen_parent",
                "train_n": use.sum(),
                "similarity": sims[top[0]],
                "nearest": training.name.iloc[top[0]],
                "measured_hit": training.loc[parent, "hit"] if held else "",
                **dict(zip(HEADS, pred[0], strict=True)),
                "ensemble_margin": margin(pred)[0],
                "neighbor_margin": margin(neighbor)[0],
            }
        )
    return pd.DataFrame(rows)


def roots(neuron, lung):
    return neuron / "research/treatment", lung / "research/treatment"


def main(args):
    brain, air = roots(args.neuron, args.lung)
    profile, meta = prompt(args.folder, args.platform, air)
    save("design.csv", meta, args.write)
    save("profiles.csv.gz", profile, args.write)
    tab = panel(air, brain)
    save("panel.csv", tab, args.write)
    pred = assay(args.neuron / "paper_watch/drug_screen", tab)
    save("assay.csv", pred, args.write)
    print(len(profile), "common genes, 4 control arrays from one line")
    print(
        pred[
            [
                "name",
                "evaluation",
                "similarity",
                "worst_tau",
                "worst_viability",
                "ensemble_margin",
                "neighbor_margin",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "platform", "neuron", "lung"):
        ap.add_argument(key, type=Path)
    ap.add_argument("--write", action="store_true")
    main(ap.parse_args())
