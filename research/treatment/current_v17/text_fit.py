"""Refit the fixed proposal search while controlling the source of drug features."""

import argparse
import gzip
import json
import sys
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, Lipinski
from transformers import AutoTokenizer

import repeat_fit as r
from repeat_fit import fit, m, s

ROOT = s.HERE / "text_controls"
HISTORY = ROOT / "models"
ARMS = ("prefix", "reference", "lengths", "kernel", "cheap")
RULES = [
    m.MAIN,
    *m.SEPARATE,
    r.ORIGINAL,
    "Example mean",
    "Random search",
    "Local search",
    "Average",
    "Negative average",
]
PLAN = "09cd2cd28932a5bffa43c9f7f23e2239c0603fe7"
DESCRIPTORS = [
    "tokens",
    "characters",
    "smiles",
    "weight",
    "atoms",
    "logp",
    "tpsa",
    "hbd",
    "hba",
    "rotatable",
    "rings",
    "charge",
    "image",
    "rna",
    "low",
    "high",
    "listed",
]


def basic(snapshot, t):
    cr = fit.cr
    v, _, _ = cr.inputs.study()
    prompts, bits = cr.cf.frozen()
    with patch.object(
        sys, "path", [p for p in sys.path if not p.endswith("/morphology")]
    ):
        tok = AutoTokenizer.from_pretrained(snapshot, local_files_only=True)
    if snapshot.name != cr.cd.REVISION:
        raise ValueError("Wrong tokenizer")
    a = prompts[prompts.state.eq("reference")]
    if list(a.key) != ["blank", *v.key]:
        raise ValueError("Key order")
    prefix = cr.unpack(bits[a.index, 0]).astype(float)
    prefix = (prefix[1:] - prefix[0])[v.test]
    if len(prefix) != len(t) or list(v[v.test].key) != list(t.key):
        raise ValueError("Wrong compounds")
    all_text = {}
    for state, key, h, txt in cr.cf.prompts(v, cr.cd.OUT, snapshot):
        if state == "reference":
            all_text[key] = (h, txt.split("\n\nSource: ")[0] + "\n\n")
    if (
        list(all_text) != a.key.tolist()
        or [v[0] for v in all_text.values()] != a.prompt_hash.tolist()
    ):
        raise ValueError("Prompt mismatch")
    records = []
    for k, z in enumerate(v[v.test].itertuples()):
        text = all_text[z.key][1]
        count = len(tok(text, add_special_tokens=False).input_ids)
        drug = z.name + "\n" + z.smiles + "\n" + f"{z.um:g}"
        mol = Chem.MolFromSmiles(z.smiles)
        if mol is None:
            raise ValueError("Bad structure")
        row = t.iloc[k]
        records.append(
            [
                count,
                len(drug),
                len(z.smiles),
                Descriptors.MolWt(mol),
                mol.GetNumAtoms(),
                Descriptors.MolLogP(mol),
                Descriptors.TPSA(mol),
                Lipinski.NumHDonors(mol),
                Lipinski.NumHAcceptors(mol),
                Lipinski.NumRotatableBonds(mol),
                Lipinski.RingCount(mol),
                Chem.GetFormalCharge(mol),
                row.image,
                row.rna,
                pd.notna(row.low),
                pd.notna(row.high),
                z.listed,
            ]
        )
    df = pd.DataFrame(np.asarray(records, float), columns=DESCRIPTORS)
    df.insert(0, "key", t.key)
    df["prefix_norm"] = np.linalg.norm(prefix, axis=1)
    if not np.isfinite(df[DESCRIPTORS + ["prefix_norm"]]).all().all():
        raise ValueError("Missing descriptors")
    return df


def receipt():
    return {
        "release": fit.pg.RELEASE,
        "plan": PLAN,
        "orders": r.RUNS,
        "arms": ARMS,
        "descriptors": DESCRIPTORS,
        "rdkit": rdBase.rdkitVersion,
        "files": {
            str(x.relative_to(s.HERE)): s.stamp(x)
            for x in (
                r.ROOT / "lock.json",
                s.HERE / "TEXT_PLAN.md",
                Path(__file__).resolve(),
                ROOT / "controls.csv",
                s.HERE / "context/embeddings.npz",
                s.HERE / "context/prompts.csv.gz",
                s.HERE / "warning_model.py",
                s.HERE / "warning_fit.py",
            )
        }
        | {"compounds": s.stamp(s.WIDE / "compounds.csv")},
    }


def prepare(snapshot, check):
    t, _ = r.frozen()
    s.save(ROOT / "controls.csv", basic(snapshot, t), check)
    s.save(ROOT / "inputs.json", receipt(), check)


def cheap(d, tr, y, te):
    a = d[tr]
    scale = a.std(0)
    mean = a.mean(0)
    scale[scale < 1.0e-12] = 1.0
    return m.linear((a - mean) / scale, y, (d[te] - mean) / scale)


def prefix_features(table):
    v, _, _ = fit.cr.inputs.study()
    t, bits = fit.cr.cf.frozen()
    p = t[t.state.eq("reference")]
    x = fit.cr.unpack(bits[p.index, 0]).astype(float)
    y = (x[1:] - x[0])[v.test]
    if list(v[v.test].key) != list(table.key):
        raise ValueError("Wrong position")
    np.testing.assert_array_equal(table.prefix_norm, np.linalg.norm(y, axis=1))
    return y


def pair(d, study, tr, y, te, arm):
    if set(study.family[tr]) & set(study.family[te]):
        raise ValueError("Training overlap")
    if arm == "cheap":
        return np.column_stack([d[te, 0], cheap(d, tr, y, te)])
    if arm == "prefix":
        return np.column_stack(
            [
                np.linalg.norm(d[te], axis=1),
                m.ridge(fit.cr.roster.kernels.cosine(d), tr, y, te),
            ]
        )
    if arm == "reference":
        return np.column_stack(
            [study.static[te, 8], m.ridge(study.kernels[9], tr, y, te)]
        )
    raise ValueError(arm)


def features(study, tr, y, te, arm, descriptors, prefix):
    # The first eight coordinates use identical chemistry and observed assays.
    first, last = study.data(tr, y, te)
    if arm in ("lengths", "kernel"):
        remove = np.arange(9 if arm == "lengths" else 8, 16, 2)
        first[:, remove] = 0.0
        last[:, remove] = 0.0
    elif arm in ("cheap", "prefix", "reference"):
        d = descriptors if arm == "cheap" else prefix
        inner = np.zeros((len(tr), 2))
        row = study.group[tr]
        for k in np.unique(row):
            v = row == k
            inner[v] = pair(d, study, tr[~v], y[~v], tr[v], arm)
        outer = pair(d, study, tr, y, te, arm)
        first[:, 8:] = np.tile(m.midrank(inner, inner), 4)
        last[:, 8:] = np.tile(m.midrank(inner, outer), 4)
    else:
        raise ValueError("Unknown control")
    if not np.isfinite(first).all() or not np.isfinite(last).all():
        raise ValueError("Missing input")
    return first, last


def path(run, group, arm):
    return HISTORY / f"run-{run:02d}-group-{group}-{arm}.json.gz"


def one(t, study, run, k, arm, d, prefix, refit, check):
    tr, te = study.split(k, 1.0)
    y = fit.labels(t.key.iloc[tr])
    x, z = features(study, tr, y, te, arm, d, prefix)
    p = path(run, k, arm)
    fresh = refit and (check or not p.exists())
    raw = None if fresh else json.loads(gzip.decompress(p.read_bytes()))
    ab = m.pairs(study.group[tr], study.family[tr], y)
    weights, log = m.search(x, ab, r.model(raw, fresh))
    log.update(
        run=run,
        group=k,
        arm=arm,
        inputs=s.stamp(ROOT / "inputs.json"),
        keys=t.key.iloc[te].tolist(),
    )
    s.save(p, log, check or not fresh)
    if not all(v["status"] == "completed" for v in log["runs"]):
        raise ValueError("Failed fit retained")
    scores = {name: z @ v for name, v in weights.items()}
    use = np.arange(16)
    if arm in ("lengths", "kernel"):
        use = np.r_[np.arange(8), np.arange(8 if arm == "lengths" else 9, 16, 2)]
    scores["Average"] = z[:, use].mean(1)
    scores["Negative average"] = -scores["Average"]
    if set(scores) != set(RULES):
        raise ValueError("Missing methods")
    print(run, k, arm, ",".join(v["status"] for v in log["runs"]), flush=True)
    return pd.DataFrame(scores, columns=RULES).assign(
        key=t.key.iloc[te].tolist(), run=run, arm=arm, fold=k
    )


def select(q):
    finish = []
    for (run, arm), g in q.groupby(["run", "arm"]):
        for name in RULES:
            h = (
                g.sort_values(["fold", name, "key"], ascending=[True, False, True])
                .groupby("fold")
                .head(m.N)
            )
            finish.append(
                h[["run", "arm", "fold", "key"]].assign(
                    rule=name, rank=h.groupby("fold").cumcount() + 1
                )
            )
    return pd.concat(finish, ignore_index=True)


def lock():
    files = [path(run, k, a) for run in r.RUNS for k in range(s.SPLITS) for a in ARMS]
    if set(files) != set(HISTORY.glob("*.json.gz")):
        raise ValueError("Draw set changed")
    files.extend(
        [ROOT / f for f in ("predictions.csv.gz", "choices.csv.gz", "inputs.json")]
    )
    return {str(f.relative_to(ROOT)): s.stamp(f) for f in files}


def frozen():
    if (
        json.loads((ROOT / "inputs.json").read_text())
        != json.loads(json.dumps(receipt()))
        or json.loads((ROOT / "lock.json").read_text()) != lock()
    ):
        raise ValueError("Input or output mismatch")
    t, q = r.frozen()
    z = s.table(ROOT / "predictions.csv.gz")
    if (
        z.duplicated(["run", "key", "arm"]).any()
        or len(z) != len(t) * len(r.RUNS) * len(ARMS)
        or not np.isfinite(z[RULES]).all().all()
    ):
        raise ValueError("Wrong panel")
    for (run, arm), v in z.groupby(["run", "arm"]):
        b = v.sort_values("key")
        if (
            arm not in ARMS
            or t.key.tolist() != b.key.tolist()
            or not np.array_equal(b.fold, r.assign(t, run))
        ):
            raise ValueError("Group order")
    pd.testing.assert_frame_equal(select(z), s.table(ROOT / "choices.csv.gz"))
    return t, q, z


def run(repeats, refit, check):
    s.save(ROOT / "inputs.json", receipt(), True)
    t, _ = r.frozen()
    study = fit.study(t)
    data = s.table(ROOT / "controls.csv")
    d = data[DESCRIPTORS].to_numpy(float)
    prefix = prefix_features(data)
    rows = []
    for run in repeats or r.RUNS:
        design = replace(study, group=r.assign(t, run))
        design.validate()
        for k in range(s.SPLITS):
            for a in ARMS:
                rows.append(one(t, design, run, k, a, d, prefix, refit, check))
    if repeats:
        return
    scores = pd.concat(rows, ignore_index=True)
    s.save(ROOT / "predictions.csv.gz", scores, check)
    s.save(ROOT / "choices.csv.gz", select(scores), check)
    s.save(ROOT / "lock.json", lock(), check)
    frozen()
    print("predictions", len(scores) * len(RULES))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prepare", type=Path)
    p.add_argument("--refit", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--repeats", type=int, nargs="+", choices=r.RUNS)
    a = p.parse_args()
    if a.prepare:
        prepare(a.prepare, a.check)
    else:
        run(a.repeats, a.refit, a.check)
