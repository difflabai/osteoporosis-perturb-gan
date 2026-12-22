"""Re-query the twelve original bone structures and blank on both v17 profiles."""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from iteration_scope import local_imports, require_local

with local_imports():
    import formulation_infer as i
    import hip_features as hf
    import hip_infer as h
    import target_data as m
require_local(i, h, hf, m)
P = m.P / "bone"
FILES = [
    Path(__file__),
    i.u.LOCK,
    h.RECEIPT,
    h.PANEL,
    i.HERE / "hip_features.py",
    i.HERE / "formulation_infer.py",
    i.HERE / "second_gene_rank.py",
]
a = m.a


def prepare(model, check):
    panel = h.panel_data()
    old = h.prompts(model, panel)
    tables = h.paired()
    diag = a.read(h.P / "diagnostics.csv").set_index(
        ["tissue", "state", "key"], verify_integrity=True
    )
    with local_imports():
        sys.path.insert(0, str(h.b.cf.CODE))
        new = [(t, *x) for t in h.TYPES for x in h.b.cf.prompts(panel, i.P / t, model)]
    tasks = []
    rows = []
    for (t, s, k, p, x), (b, state, key, q, y) in zip(old, new, strict=True):
        if (t, s, k) != (b, state, key) or diag.at[(t, s, k), "prompt_hash"] != p:
            raise ValueError("Baseline changed")
        if s != "generated":
            if p != q or x != y:
                raise ValueError("Control changed")
            continue
        rows.append(dict(tissue=t, key=k, prior=p, current=q, **i.shifted(x, y)))
        tasks.append((t, k, q, y))
    for t in h.TYPES:
        pd.testing.assert_frame_equal(
            tables[t], i.values(i.BP, t, False), check_exact=True
        )
        pd.testing.assert_frame_equal(
            tables[t][["direct", "projected"]],
            i.values(i.BP, t, True)[["direct", "projected"]],
            check_exact=True,
        )
    if len(tasks) != 26 or len({r[2] for r in tasks}) != 26:
        raise ValueError("Panel changed")
    a.publish(P / "prompts.csv", pd.DataFrame(rows), check)
    a.publish(
        P / "requests.json",
        {p.name: m.s.digest(p) for p in [*FILES, P / "prompts.csv"]},
        check,
    )
    print(len(tasks), "changed biological prompts to evaluate twice", flush=True)
    return tasks


def scores(check=True):
    panel = h.panel_data()
    tsv = a.read(P / "prompts.csv")
    calls = a.read(P / "diagnostics.csv")
    proof = {p.name: m.s.digest(p) for p in [*FILES, P / "prompts.csv"]}
    a.publish(P / "requests.json", proof, True)
    if len(calls) != 26 or not calls.repeated.all():
        raise ValueError("Missing prompt")
    pd.testing.assert_frame_equal(
        tsv[["tissue", "key", "current"]],
        calls[["tissue", "key", "current"]],
        check_exact=True,
    )
    out = pd.DataFrame({"key": panel.name})
    hashes = {}
    for t in h.TYPES:
        if list(calls[calls.tissue.eq(t)].key) != ["blank", *panel.key]:
            raise ValueError("Wrong prompt order")
        with np.load(P / (t + ".npz"), allow_pickle=False) as z:
            v = z["vectors"]
        hashes[t] = i.bf.data_hash(v)
        val = hf.r.by_position(v.astype(float))["balanced"]
        table = i.values(i.BP, t, True)
        sign = -1 if t == "formation" else 1
        out[t] = sign * hf.r.daily.cosine(val, table.generated.to_numpy(float))
    out["structure_score"] = (out.formation + out.breakdown) / 2
    if not np.isfinite(out.structure_score).all():
        raise ValueError("Missing projection")
    a.publish(P / "scores.csv", out, check)
    a.publish(
        P / "predictions.json",
        {
            "vectors": hashes,
            "environment": i.ENV,
            "files": {
                p.name: m.s.digest(p)
                for p in [P / "requests.json", P / "scores.csv", P / "diagnostics.csv"]
            },
        },
        check,
    )
    return out


@torch.inference_mode()
def run(model, device, check):
    tasks = prepare(model, True)
    tok, net, env = i.bf.load(model, device)
    if env != i.ENV:
        raise ValueError("Changed CellGemma environment")
    pd.testing.assert_frame_equal(
        i.read(i.HERE / "multi/tokens.csv.gz"), i.mi.tokens(tok, model)
    )
    rows = []
    for t in h.TYPES:
        keys = [r for r in tasks if r[0] == t]
        vocab = i.bf.sign_vocab(tok, list(i.values(i.BP, t, True).index), keys[0][-1])
        vectors = []
        for _, k, q, text in keys:
            v, stats = i.repeat(net, tok, text, vocab, device, q, None)
            rows.append(dict(tissue=t, key=k, current=q, repeated=True, **stats))
            vectors.append(v)
            print(t, len(rows), "/", len(tasks), flush=True)
        block = np.stack(vectors)
        path = P / (t + ".npz")
        if check:
            with np.load(path, allow_pickle=False) as z:
                np.testing.assert_array_equal(z["vectors"], block)
        else:
            np.savez_compressed(path, vectors=block)
    a.publish(P / "diagnostics.csv", pd.DataFrame(rows), check)
    scores(check)
    scores(True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model", type=Path, nargs="?")
    cli.add_argument("--wheel", type=Path)
    cli.add_argument("--device", default="cuda:0")
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--prepare", action="store_true")
    args = cli.parse_args()
    i.u.frozen()
    if args.model:
        i.u.fit.setup(args.wheel)
        if args.prepare:
            prepare(args.model, args.check)
        else:
            run(args.model, args.device, args.check)
    else:
        print(len(scores()), "saved molecules")
