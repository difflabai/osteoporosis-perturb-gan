"""Evaluate the five structures under the two verified bone profiles."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from iteration_scope import local_imports, require_local

with local_imports():
    import pressure_panel as panel
    from pressure_panel import HERE, IDS, PANEL, P
with local_imports():
    import active_receipts
    import active_release as active
    import hip_infer as hip
    from hip_infer import (
        STATES,
        TYPES,
        b,
        bf,
        f,
        fingerprint,
        mi,
        original,
        paired,
        predict_twice,
        publish,
        read,
        stamp,
    )
require_local(panel, hip, active, active_receipts, hip.b, hip.f, hip.bf)
PLAN = "5374331b6446835944b8914f125b417173af80c3"
FILES = [
    PANEL,
    b.REQUEST,
    panel.PLAN,
    HERE / "pressure_panel.py",
    HERE / "pressure_infer.py",
    HERE / "active_models.csv",
    HERE / "active_receipts.py",
    HERE / "hip_infer.py",
    HERE / "second_gene.py",
    HERE / "second_gene/receipts.json",
    HERE / "blood_first.py",
    HERE / "multi/tokens.csv.gz",
    HERE / "context/differences.csv.gz",
]
RECEIPT = P / "prediction.json"


def panel_data():
    active.configuration()
    if (
        stamp(panel.PLAN)
        != "c296aa7a2608ca4ef3f21d6892b477f2fa15207a6954563e224281e884b9d0ba"
        or stamp(PANEL)
        != "7956701c8494a8888152f8884b61e356e40e8a6c8767abc29bbe4ed880f5f598"
    ):
        raise ValueError("Different drug selection")
    hip.panel_data()
    t = read(PANEL)
    if (
        dict(zip(t.key, t.name.str.removesuffix(" anhydrous"), strict=True)) != IDS
        or not t.um.eq(1.0).all()
    ):
        raise ValueError("Unexpected panel")
    return t


def prompts(model, panel):
    if model.name != bf.SNAPSHOT:
        raise ValueError("Changed model")
    with local_imports():
        sys.path.insert(0, str(b.cf.CODE))
        values = [(t, *x) for t in TYPES for x in b.cf.prompts(panel, b.F / t, model)]
    expected = [(t, s, k) for t in TYPES for s in STATES for k in ["blank", *panel.key]]
    if [(t, s, k) for t, s, k, h, v in values] != expected or len(
        {h for t, s, k, h, v in values}
    ) != 48:
        raise ValueError("Wrong prompts")
    return values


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
        or len(stats) != 48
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


@torch.inference_mode()
def run(model, device, cache, check, inspect, wheel):
    active.audit(wheel)
    active_receipts.run(True, None)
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
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--inspect", action="store_true")
    args = parser.parse_args()
    if args.model is None:
        if not args.check or args.cache or args.inspect or args.wheel:
            parser.error("Pass a snapshot or --check for saved predictions")
        frozen()
    elif args.wheel:
        run(**vars(args))
    else:
        parser.error("Supply the release wheel with the snapshot")
