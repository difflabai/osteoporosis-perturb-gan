"""Freeze, generate and replay CellGemma osteoclast predictions without fracture labels."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from compounds import HERE, PARENTS, PROBES, save

if str(PROBES) not in sys.path:
    sys.path.insert(0, str(PROBES))

import whole
from decisions import aggregate, centered, score
from probes import SEED
from run_probes import original_inputs

CAP = 8192
PROFILES = {"day9", "oc_like"}


def seal():
    t = pd.read_csv(HERE / "panel.csv", dtype={"um": str})
    if (
        list(zip(t.name, t.cid, t.key, strict=True)) != PARENTS
        or not t.um.eq("0.1").all()
    ):
        raise ValueError("Unexpected drug panel")
    from rdkit import Chem

    if not all(
        Chem.MolToInchiKey(Chem.MolFromSmiles(r.smiles)) == r.key
        for r in t.itertuples()
    ):
        raise ValueError("Parent identity mismatch")
    return t.to_dict("records")


def recipe(folder, panel, selected=()):
    from generate import SEEDS, batches

    assert SEED == tuple(SEEDS)

    def schedule(_, sd):
        for name, c, prompts, base in batches(folder, sd, panel=panel, cap=CAP):
            if selected and c["profile"] not in selected:
                continue
            assert len(c["keys"]) == len(prompts) == len(set(c["keys"])) == 14
            assert (
                c["prompt_sha256"]
                == hashlib.sha256(json.dumps(prompts).encode()).hexdigest()
            )
            yield name, {**c, "project": "fractures"}, prompts, base

    return schedule


def seal_schedule(schedule, sd, write):
    rows = [
        {
            "file": name,
            "genes": len(base),
            "profile": c["profile"],
            "seed": c["seed"],
            "rows": len(prompts),
            "cap": c["cap"],
            "revision": c["revision"],
            "sha256": c["prompt_sha256"],
        }
        for name, c, prompts, base in schedule(None, sd)
    ]
    assert {r["profile"] for r in rows} == PROFILES and len(rows) == len(
        {r["file"] for r in rows}
    ) == 6
    save(HERE, "prompts.csv", pd.DataFrame(rows), write)
    files = [
        HERE / "panel.csv",
        whole.source(HERE),
        HERE.parents[1] / "genistein/model/inputs.csv",
        HERE.parents[1] / "ffar4/model/whole.py",
        HERE.parents[1] / "ffar4/model/decisions.py",
    ]
    hashes = [
        {
            "source": str(f.relative_to(HERE.parents[3])),
            "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
        }
        for f in files
    ]
    save(HERE, "inputs.csv", pd.DataFrame(hashes), write)


def contrasts(v, genes):
    if not {"blank1", "blank2"} <= set(v):
        raise ValueError("Missing control")
    gap = np.linalg.norm(v["blank1"] - v["blank2"])
    base = (v["blank1"] + v["blank2"]) / 2
    active = {
        k.split("@")[0]: y - base for k, y in v.items() if not k.startswith("blank")
    }
    if len(active) != len(v) - 2:
        raise ValueError("Repeated parent with varying concentrations")
    return pd.DataFrame(active, index=genes).sort_index(axis=1), gap


@torch.inference_mode()
def replay(schedule, sd):
    from score import decode, decoder

    torch.set_num_threads(1)
    net = decoder(sd)
    records = []
    profiles = {}
    files = set()
    for name, c, _, base in schedule(None, sd):
        files.add(name)
        file = json.loads((HERE / "draws" / name).read_text())
        if file["config"] != c:
            raise ValueError(name)
        profile = c["profile"]
        seed = c["seed"]
        v = {}
        batch = []
        for key, row in zip(c["keys"], file["rows"], strict=True):
            assert row["truncated"] == (row["tokens"] == CAP)
            v[key], n, k = decode(row, base, net)
            batch.append(
                {
                    "profile": profile,
                    "seed": seed,
                    "name": key.split("@")[0],
                    "tokens": row["tokens"],
                    "capped": row["truncated"],
                    "recognized": n,
                    "distinct": k,
                }
            )
        frame, noise = contrasts(v, base.index)
        assert len(frame.columns) == 12 and np.isfinite(frame).all().all()
        for r in batch:
            r["blank_distance"] = noise
            if r["name"] in frame:
                dist = np.linalg.norm(frame[r["name"]])
                r.update(distance=dist, above=int(dist > noise))
        records += batch
        by = profiles.setdefault(profile, {})
        assert seed not in by
        by[seed] = frame
    assert files == {p.name for p in (HERE / "draws").glob("*.json")}
    return profiles, pd.DataFrame(records)


def project(samples, refs):
    rows = []
    hits = []
    for p, by in samples.items():
        if set(by) != set(SEED):
            raise ValueError(p)
        parent = by[SEED[0]]
        assert all(
            q.columns.equals(parent.columns) and q.index.equals(parent.index)
            for q in by.values()
        )
        for s in SEED:
            left = centered(by[s].values)
            right = centered(
                np.mean([d.values for h, d in by.items() if h != s], axis=0)
            )
            match = left.T @ right
            for i, name in enumerate(parent.columns):
                best = np.flatnonzero(match[i] >= match[i].max() - 1e-12)
                winner = parent.columns[best[0]] if len(best) == 1 else "tie"
                hits.append(
                    {
                        "profile": p,
                        "seed": s,
                        "name": name,
                        "best": winner,
                        "exact": int(winner == name),
                        "cosine": match[i, i],
                    }
                )
        for omit in [None, *SEED]:
            use = [by[k] for k in SEED if k != omit]
            mean = sum(use) / len(use)
            for label, axis in refs[p].items():
                if not label.startswith("whole_"):
                    continue
                cos, n = score(mean, axis)
                for name, val in zip(mean, cos, strict=True):
                    rows.append(
                        {
                            "profile": p,
                            "seed_set": "mean" if omit is None else f"omit_{omit}",
                            "key": name,
                            "score": val,
                            "genes": n,
                            "rule": label.removeprefix("whole_"),
                        }
                    )
    raw = pd.DataFrame(rows)
    grouped = aggregate(raw).rename(columns={"key": "name"})
    return raw, grouped, pd.DataFrame(hits)


def main(args):
    sources, directions = original_inputs(args.neuron, args.airway)
    refs = whole.add("osteoclast", HERE, directions["osteoclast"])
    from generate import run, snapshot

    sd = snapshot()
    panel = seal()
    folder = sources["osteoclast"]
    plan = recipe(folder, panel)
    seal_schedule(plan, sd, args.plan and args.write)
    if args.plan:
        return
    if args.generate:
        selection = set(args.profiles)
        assert selection <= PROFILES
        run([HERE], args.device, recipe(folder, panel, selection))
        if selection:
            return
    samples, qa = replay(plan, sd)
    raw, means, hits = project(samples, refs)
    assert means.shape[0] == 6 * 12 * 4 and raw.genes.nunique() == 1
    for name, t in [
        ("draw_qc", qa),
        ("projections", raw),
        ("scores", means),
        ("retrieval", hits),
    ]:
        save(HERE, name + ".csv", t, args.write)
    print(qa.groupby("profile").capped.sum())
    print(hits.groupby("profile").exact.sum())
    print(qa.groupby("name").above.sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("neuron", type=Path)
    parser.add_argument("airway", type=Path)
    parser.add_argument("--device", default="cuda:1")
    parser.add_argument("--profiles", nargs="*", default=[])
    for mode in ["plan", "generate", "write"]:
        parser.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    if (args.plan and args.generate) or (args.profiles and not args.generate):
        parser.error("Use --profiles only when generating. Plan separately.")
    main(args)
