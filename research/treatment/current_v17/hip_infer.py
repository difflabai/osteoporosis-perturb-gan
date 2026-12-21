"""Run paired CellGemma inference on the two locked bone profiles."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from rdkit import Chem

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_bridge as b
with local_imports():
    import second_gene as f
    from second_gene import HERE, STATES, bf, mi, publish, read, stamp
require_local(b, f, bf, mi, b.cf)
ROOT = HERE.parent
FRACTURES = ROOT / "fractures"
P = HERE / "hip_forecast"
PLAN = "6aec2c93a92e4bc0331041067860b4d9fb065f8f"
PANEL = FRACTURES / "model/panel.csv"
TYPES = b.TYPES
METHODS = STATES[1:]
FILES = [
    PANEL,
    b.REQUEST,
    HERE / "HIP_FORECAST_PLAN.md",
    HERE / "hip_infer.py",
    HERE / "second_gene.py",
    HERE / "second_gene/receipts.json",
    HERE / "blood_first.py",
    HERE / "multi/tokens.csv.gz",
    HERE / "context/differences.csv.gz",
]
RECEIPT = P / "prediction.json"


def fingerprint(files):
    return {str(p.relative_to(ROOT)): stamp(p) for p in files}


def panel_data():
    if (
        stamp(b.REQUEST)
        != "55978344f46b324d54fc4b7a0be049d67d5375bc6ada52d2d880790dac52bed3"
        or b.request() != json.loads(b.REQUEST.read_text())
        or stamp(PANEL)
        != "83740128f606effbbaa882970eb9a7b953c919564bc4fe8e77c5246ef8d24d6d"
    ):
        raise ValueError("Mismatched molecules or tissue")
    v = read(PANEL)
    if (
        not v.name.is_unique
        or len(v) != 12
        or not v.um.eq(0.1).all()
        or [Chem.MolToInchiKey(Chem.MolFromSmiles(r.smiles)) for r in v.itertuples()]
        != list(v.key)
        or not v.key.is_unique
    ):
        raise ValueError("Wrong structure or model input")
    return v


def paired():
    mi.verify()
    vocab = read(HERE / "multi/tokens.csv.gz").set_index("gene", verify_integrity=True)
    form = read(b.F / "differences.csv.gz").set_index("gene", verify_integrity=True)
    old = read(HERE / "context/differences.csv.gz").set_index(
        "gene", verify_integrity=True
    )
    g = vocab.index[vocab.index.isin(form.index) & vocab.index.isin(old.index)]
    pd.testing.assert_frame_equal(
        old.loc[g, list(METHODS)], vocab.loc[g, list(METHODS)], check_exact=True
    )
    if len(g) < 4000 or not vocab.token.is_unique:
        raise ValueError("Coverage changed")
    return {t: a.loc[g, list(METHODS)] for t, a in zip(TYPES, (form, old), strict=True)}


def prompts(model, panel):
    if model.name != bf.SNAPSHOT:
        raise ValueError("Unexpected model")
    with local_imports():
        import sys

        sys.path.insert(0, str(b.cf.CODE))
        values = [(t, *x) for t in TYPES for x in b.cf.prompts(panel, b.F / t, model)]
    if [(t, s, k) for t, s, k, h, v in values] != [
        (t, s, k) for t in TYPES for s in STATES for k in ["blank", *panel.key]
    ] or len({h for t, s, k, h, v in values}) != 104:
        raise ValueError("Unexpected prompts")
    return values


def original():
    return json.loads((f.P / "receipts.json").read_bytes())["environment"]


def frozen():
    panel = panel_data()
    tissues = paired()
    keys = ["blank", *panel.key]
    receipt = json.loads(RECEIPT.read_bytes())
    stats = read(P / "diagnostics.csv")
    if (
        receipt["inputs"] != fingerprint([*FILES, P / "diagnostics.csv"])
        or receipt["plan"] != PLAN
        or receipt["environment"] != original()
        or receipt["keys"] != keys
        or len(stats) != stats.prompt_hash.nunique()
        or len(stats) != 104
        or not stats.confirmed.all()
        or receipt["genes"] != list(tissues[TYPES[0]].index)
    ):
        raise ValueError("Check input and run identities")
    out = {}
    for t in TYPES:
        out[t] = {}
        for s in STATES:
            label = t + "_" + s
            table = stats[(stats.state == s) & (stats.tissue == t)]
            with np.load(P / (label + ".npz"), allow_pickle=False) as z:
                v = z["vectors"]
            f.verify(v, table, keys, tissues[t])
            if receipt["digests"][label] != bf.data_hash(v):
                raise ValueError("Unexpected prediction")
            out[t][s] = v.astype(float)
    return panel, tissues, out


def predict_twice(net, tok, text, vocab, device, folder, digest):
    dest = folder / (digest + ".npz") if folder else None
    if dest and dest.exists():
        with np.load(dest, allow_pickle=False) as z:
            item = z["vec"]
            stats = json.loads(z["stats"].item())
            if z["digest"].item() != bf.data_hash(item) or z["text"].item() != digest:
                raise ValueError("Changed local cache")
            return item, stats
    y, stats = f.infer(net, tok, text, vocab, device)
    again, other = f.infer(net, tok, text, vocab, device)
    np.testing.assert_array_equal(y, again)
    if stats != other:
        raise ValueError("Inconsistent repeated prediction")
    if dest:
        tmp = dest.with_suffix(".tmp.npz")
        np.savez(
            tmp,
            vec=y,
            stats=json.dumps(stats, sort_keys=True, allow_nan=False),
            digest=bf.data_hash(y),
            text=digest,
        )
        tmp.replace(dest)
    return y, stats


@torch.inference_mode()
def run(model, device, cache, check, inspect):
    panel = panel_data()
    tissues = paired()
    genes = list(tissues[TYPES[0]].index)
    batch = prompts(model, panel)
    print(len(genes), "genes", len(batch), "prompts", flush=True)
    if inspect:
        return
    tok, net, env = bf.load(model, device)
    pd.testing.assert_frame_equal(
        read(HERE / "multi/tokens.csv.gz"), mi.tokens(tok, model)
    )
    if env != original():
        raise ValueError("Changed environment")
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        file = cache / "receipt.json"
        if check or (not file.exists() and any(cache.iterdir())):
            raise ValueError("Use an empty private folder for resumption")
        publish(
            file.resolve(),
            {
                "inputs": fingerprint(FILES),
                "environment": env,
                "hashes": [h for _, _, _, h, _ in batch],
            },
            file.exists(),
        )
    keys = ["blank", *panel.key]
    stats = []
    digests = {}
    if not check:
        P.mkdir(parents=True, exist_ok=True)
    for t in TYPES:
        for s in STATES:
            group = [a for a in batch if a[:2] == (t, s)]
            label = t + "_" + s
            vocab = bf.sign_vocab(tok, genes, group[0][-1])
            vectors = []
            for i, (_, _, k, h, text) in enumerate(group):
                v, info = predict_twice(net, tok, text, vocab, device, cache, h)
                stats.append(
                    dict(
                        tissue=t, state=s, key=k, prompt_hash=h, confirmed=True, **info
                    )
                )
                vectors.append(v)
                if i % 4 == 0:
                    print(
                        label,
                        i,
                        k,
                        round(info["joint"], 4),
                        round(torch.cuda.max_memory_reserved() / 2**30, 2),
                        flush=True,
                    )
            a = np.stack(vectors)
            f.verify(a, pd.DataFrame(stats[-len(group) :]), keys, tissues[t])
            digests[label] = bf.data_hash(a)
            path = P / (label + ".npz")
            if check:
                with np.load(path, allow_pickle=False) as z:
                    np.testing.assert_array_equal(z["vectors"], a)
            else:
                np.savez_compressed(path, vectors=a)
    publish(P / "diagnostics.csv", pd.DataFrame(stats), check)
    publish(
        RECEIPT,
        {
            "inputs": fingerprint([*FILES, P / "diagnostics.csv"]),
            "plan": PLAN,
            "keys": keys,
            "genes": genes,
            "digests": digests,
            "environment": env,
        },
        check,
    )
    frozen()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, nargs="?")
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--inspect", action="store_true")
    args = parser.parse_args()
    if args.model is None:
        if not args.check or args.cache or args.inspect:
            parser.error("Pass a snapshot or --check for saved predictions")
        frozen()
    else:
        run(args.model, args.device, args.cache, args.check, args.inspect)
