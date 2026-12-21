"""Run the same drugs through CellGemma with matched bone formation and breakdown inputs."""

import argparse
import hashlib
import json
import sys
import time
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from transformers.integrations import hub_kernels as _hf_kernels  # noqa: F401

from iteration_scope import local_imports, require_local

with local_imports():
    import formation_profiles as p
    from formation_profiles import HERE, publish, read, stamp
with local_imports():
    import context_rank as r
require_local(p, r, r.cd, r.cf)
cf = r.cf
ROOT = r.ROOT
WIDE = r.WIDE
TYPES = ("formation", "breakdown")
STATES = r.cd.CONTEXTS
F = HERE / "formation_bridge"
PROMPTS = F / "prompts.csv.gz"
INFER = F / "inference.json"
REQUEST = F / "request.json"
PLAN = "ebd322a59ccd03568682566167e4ad934dbb189d"
if r.D != "osteo":
    raise ValueError("Not a bone study")


def profiles(root):
    h, genes = p.frozen()
    old = read(r.OUT / "profiles.csv.gz").set_index("gene", verify_integrity=True)
    dist = (
        read(ROOT / "cell_state/profiles.csv.gz")
        .set_index("gene", verify_integrity=True)
        .reference
    )
    ids = read(p.P / "profile_map.csv.gz")
    x, _, g = p.f.data(root)
    np.testing.assert_array_equal(g, genes)
    np.testing.assert_array_equal(genes, ids.target)
    full = [train for name, train, _, _ in p.f.jobs() if name.endswith("-16")]
    if len(full) != 5 or not np.all(np.bincount(np.concatenate(full)) == 4):
        raise ValueError("Unbalanced reference")
    base = np.mean([x[0, train].mean(axis=0) for train in full], axis=0)
    np.testing.assert_allclose(base, x[0].mean(axis=0), atol=1e-12, rtol=0)
    t = pd.DataFrame(dict(reference=base, **p.average(h)))
    use = (
        ids.shared
        & ~ids.gene.duplicated(keep=False)
        & ids.gene.isin(old.index)
        & ids.gene.isin(dist.index)
    )
    t = t.loc[use].set_axis(ids.loc[use, "gene"]).sort_index()
    frozen = old.loc[t.index, list(STATES)]
    if len(t) != 13241 or list(t) != list(STATES):
        raise ValueError("Unexpected overlap")
    new = r.cd.transfer(t, dist)
    control = frozen.copy()
    for col in STATES:
        order = control[col].sort_values(ascending=False, kind="stable").index
        control.loc[order, col] = np.sort(dist.loc[t.index].to_numpy())[::-1]
    return t[list(p.METHODS)], new, control


def drugs():
    t = read(WIDE / "compounds.csv")
    if (
        len(t) != 151
        or not t.key.is_unique
        or t.test.sum() != 79
        or not t.um.eq(3).all()
    ):
        raise ValueError("Molecule roster")
    return t


def prompts(model):
    v = drugs()
    with local_imports():
        sys.path.insert(0, str(cf.CODE))
        for tissue in TYPES:
            for state, key, h, s in cf.prompts(v, F / tissue, model):
                yield tissue, state, key, h, s


def request():
    sources = [
        HERE / "FORMATION_BRIDGE_PLAN.md",
        HERE / "formation_bridge.py",
        p.P / "lock.json",
        r.OUT / "inference.json",
        r.OUT / "profiles.json",
        cf.CODE / "generate.py",
        cf.CODE / "cell_state/encode.py",
        cf.CODE / "cell_state/study.py",
        HERE / "context_forward.py",
        HERE / "context_data.py",
        HERE / "context_rank.py",
        WIDE / "compounds.csv",
        WIDE / "vectors.py",
        WIDE / "roster.py",
        F / "differences.csv.gz",
        PROMPTS,
        F / "input_genes.csv",
        *[F / t / "profiles.csv.gz" for t in TYPES],
    ]

    def key(path):
        if path.is_relative_to(ROOT):
            return str(path.relative_to(ROOT))
        return "copd/" + str(path.relative_to(cf.CODE))

    return {
        "plan": PLAN,
        "revision": r.cd.REVISION,
        "inputs": {key(path): stamp(path) for path in sources},
    }


def inspect(model, check):
    tab = []
    names = {}
    for tissue, state, key, h, s in prompts(model):
        tab.append({"tissue": tissue, "state": state, "key": key, "prompt_hash": h})
        if key == "blank":
            words = (
                s.split("\n\nSource: ")[1]
                .split("\n\nMean Global prediction: ")[0]
                .split()
            )
            if len(words) != 1000 or len(set(words)) != 1000:
                raise ValueError("Truncated panel")
            names[tissue, state] = words
    rows = []
    for (ta, sa), a in names.items():
        for (tb, sb), b in names.items():
            rows.append(
                {
                    "tissue": ta,
                    "state": sa,
                    "other": tb,
                    "control": sb,
                    "overlap": len(set(a) & set(b)),
                    "same_position": sum(x == y for x, y in zip(a, b, strict=True)),
                }
            )
    out = pd.DataFrame(tab)
    if (
        len(out) != 1216
        or out.duplicated(["tissue", "state", "key"]).any()
        or len(rows) != 64
    ):
        raise ValueError("Missing state")
    publish(PROMPTS, out, check)
    publish(F / "input_genes.csv", pd.DataFrame(rows), check)
    publish(REQUEST, request(), check)
    print(len(out), out.prompt_hash.nunique(), "distinct prompts", flush=True)


def prepare(root, model, check):
    r.cd.frozen()
    diff, new, old = profiles(root)
    publish(F / "differences.csv.gz", diff.reset_index(), check)
    for name, t in zip(TYPES, [new, old], strict=True):
        publish(F / name / "profiles.csv.gz", t.reset_index(), check)
    inspect(model, check)


def audit(t, bits):
    if bits.shape != (1216, 2, cf.WIDTH) or bits.dtype != np.uint16:
        raise ValueError("Embedding size")
    roster = ["blank", *drugs().key]
    for (tissue, state), a in t.groupby(["tissue", "state"]):
        if tissue not in TYPES or state not in STATES or a.key.tolist() != roster:
            raise ValueError("Drug mismatch")
    z = cf.unpack(bits)
    if not np.isfinite(z).all() or (np.linalg.norm(z, axis=-1) <= 0).any():
        raise ValueError("Invalid hidden state")
    h = t.prompt_hash.to_numpy(str)
    _, first, ix = np.unique(h, return_index=True, return_inverse=True)
    np.testing.assert_array_equal(bits[first[ix]], bits)
    pre = z[:, 0].reshape(8, len(roster), cf.WIDTH).astype(float)
    unit = pre / np.linalg.norm(pre, axis=-1, keepdims=True)
    worst = float((unit * unit[:1]).sum(axis=-1).min())
    if worst < 0.999:
        raise ValueError("Prefix drift")
    return {
        "bits_sha256": hashlib.sha256(bits.astype("<u2").tobytes()).hexdigest(),
        "rows": len(t),
        "distinct": len(first),
        "prefix_min": worst,
        "prefix_exact": int(np.all(pre == pre[:1], axis=(0, 2)).sum()),
    }


def archive(t, bits):
    return {
        "model": cf.expected(),
        "checks": audit(t, bits),
        "request": stamp(REQUEST),
        "original_blank_verified": True,
    }


def frozen():
    r.cd.frozen()
    if json.loads(REQUEST.read_text()) != request():
        raise ValueError("Changed experiment")
    t = read(PROMPTS)
    rows = []
    for k in TYPES:
        with np.load(F / k / "embeddings.npz", allow_pickle=False) as data:
            np.testing.assert_array_equal(
                data["index"], t.loc[t.tissue.eq(k), "prompt_hash"]
            )
            rows.append(data["states"])
    bits = np.concatenate(rows)
    if archive(t, bits) != json.loads(INFER.read_text()):
        raise ValueError("Changed features")
    return t, bits


def infer(model, folder, device, check):
    with local_imports():
        sys.path[:0] = [str(cf.CODE / "cell_state"), str(cf.CODE)]
        import study
        import torch
        from encode import emit, save_row
        from transformers import AutoModelForCausalLM

        _, blank, original = cf.previous_blank(drugs(), model)
    if folder.resolve().is_relative_to(HERE.parents[2]):
        raise ValueError("Keep cache outside Git")
    folder.mkdir(parents=True, exist_ok=True)
    guard = folder / "request.json"
    if guard.exists() and guard.read_bytes() != REQUEST.read_bytes():
        raise ValueError("Different request")
    guard.write_bytes(REQUEST.read_bytes())
    net = AutoModelForCausalLM.from_pretrained(
        model, device_map={"": device}, dtype=torch.bfloat16
    ).eval()
    env = {
        "revision": model.name,
        "torch": str(torch.__version__),
        "transformers": version("transformers"),
        "precision": "bfloat16",
        "attention": net.config._attn_implementation,
        "hardware": torch.cuda.get_device_name(device),
        "positions": ["pre_source", "last"],
        "batch": 1,
    }
    if env != cf.expected() or net.config.hidden_size != cf.WIDTH:
        raise ValueError("Changed network")
    t = read(PROMPTS)
    rows = []
    start = time.monotonic()
    with torch.inference_mode(), patch.object(study, "snapshot", return_value=model):

        def call(h, s):
            return emit(net.model, device, study.encoded({h: s})[h])

        np.testing.assert_array_equal(call(cf.digest(blank), blank), original)
        print("Earlier blank reproduced", flush=True)
        for i, ((tissue, state, key, h, s), entry) in enumerate(
            zip(prompts(model), t.itertuples(index=False, name=None), strict=True)
        ):
            if (tissue, state, key, h) != entry:
                raise ValueError("Changed intervention or profile")
            file = folder / (h + ".npy")
            if not file.exists():
                save_row(folder, h, call(h, s))
            rows.append(np.load(file, allow_pickle=False))
            if i % 100 == 0:
                print(
                    i + 1,
                    len(t),
                    tissue,
                    state,
                    round(time.monotonic() - start, 1),
                    flush=True,
                )
    bits = np.stack(rows)
    result = archive(t, bits)
    if not check:
        for tissue in TYPES:
            mask = t.tissue.eq(tissue)
            np.savez_compressed(
                F / tissue / "embeddings.npz",
                index=t.loc[mask, "prompt_hash"].to_numpy(str),
                states=bits[mask.to_numpy()],
            )
    publish(INFER, result, check)
    _, saved = frozen()
    np.testing.assert_array_equal(saved, bits)
    print(result["checks"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--check", action="store_true")
    a = parser.parse_args()
    if a.root:
        prepare(a.root, a.model, a.check)
    else:
        inspect(a.model, True)
    if a.cache:
        infer(a.model, a.cache, a.device, a.check)
    elif a.check:
        frozen()
