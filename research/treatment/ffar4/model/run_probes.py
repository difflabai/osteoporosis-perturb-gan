"""Use the frozen ALZ sampling implementation on two sets of functional comparators."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

import whole
from probes import GENES, HERE, OSTEO, SEED, destination, save

BASE = OSTEO / "genistein/model"
sys.path.insert(0, str(BASE))
from infer import setup, subtract
from priority import contrasts

CAP = 8192


def original_inputs(neuron, lung):
    """Verify all shared inputs. This replays input hashes, without opening the held array."""
    inputs = setup(neuron, lung)
    directions = contrasts(inputs)
    assert (set(inputs) - {"assay"}) == set(directions)
    return inputs, directions


def generator(task, folder, dest, restrict):
    from generate import SEEDS, batches

    assert tuple(SEEDS) == SEED
    panel = pd.read_csv(dest / "panel.csv", dtype=str).to_dict("records")
    assert len(panel) == 8

    def schedule(_, sd):
        for file, c, prompts, base in batches(folder, sd, panel=panel, cap=CAP):
            if restrict and c["profile"] not in restrict:
                continue
            assert len(set(c["keys"])) == len(prompts) == 10
            assert (
                c["prompt_sha256"]
                == hashlib.sha256(json.dumps(prompts).encode()).hexdigest()
            )
            yield file, {**c, "project": task}, prompts, base

    return schedule


def plan(task, dest, schedule, sd, refs, write):
    rows = []
    coverage = []
    for file, c, prompts, base in schedule(None, sd):
        p = c["profile"]
        rows.append(
            {
                "file": file,
                "seed": c["seed"],
                "project": task,
                "profile": p,
                "rows": len(prompts),
                "genes": len(base),
                "limit": c["cap"],
                "revision": c["revision"],
                "prompt_sha256": c["prompt_sha256"],
            }
        )
        if c["seed"] == SEED[0]:
            before = prompts[0].split("\nSource: ")[1].split("\n")[0].split()
            after = (
                prompts[0].split("\nMean Global prediction: ")[1].split("\n")[0].split()
            )
            assert len(before) == len(after) == 1000
            for sym in GENES[task]:
                coverage.append(
                    {
                        "profile": p,
                        "gene": sym,
                        "in_profile": sym in base,
                        "in_v17": sym in refs[p]["v17"],
                        "source_rank": before.index(sym) + 1
                        if sym in before
                        else np.nan,
                        "mean_rank": after.index(sym) + 1 if sym in after else np.nan,
                    }
                )
    assert len(rows) == len(refs) * len(SEED) and len({r["file"] for r in rows}) == len(
        rows
    )
    save(dest, "prompts.csv", pd.DataFrame(rows), write)
    cov = pd.DataFrame(coverage)
    save(dest, "coverage.csv", cov, write)
    extra = pd.read_csv(BASE / "inputs.csv")
    extra = extra[
        extra.project.isin([task, "neuron", "all"]) & ~extra.item.eq("panel")
    ].copy()
    repo = dest.parents[3]
    for file in [
        dest / "panel.csv",
        whole.source(dest),
        *(
            [HERE / "function.csv.gz", HERE / "abundance.csv"]
            if task == "osteoclast"
            else []
        ),
    ]:
        extra.loc[len(extra) + 100] = [
            task,
            file.name,
            str(file.relative_to(repo)),
            hashlib.sha256(file.read_bytes()).hexdigest(),
        ]
    save(dest, "inputs.csv", extra, write)
    print(task, len(rows), "batches", len(rows) * 10, "sequences", flush=True)
    print(
        cov.groupby("gene")[["in_profile", "in_v17", "source_rank", "mean_rank"]]
        .agg(
            {
                "in_profile": "sum",
                "in_v17": "sum",
                "source_rank": "count",
                "mean_rank": "count",
            }
        )
        .to_string(),
        flush=True,
    )


@torch.inference_mode()
def decode_rows(dest, schedule, sd):
    from score import decode, decoder

    torch.set_num_threads(1)
    net = decoder(sd)
    reports = []
    states = {}
    expected = set()
    for file, c, _, base in schedule(None, sd):
        expected.add(file)
        raw = json.loads((dest / "draws" / file).read_text())
        assert raw["config"] == c
        p, seed = c["profile"], c["seed"]
        values = {}
        meta = []
        for key, row in zip(c["keys"], raw["rows"], strict=True):
            assert row["truncated"] == (row["tokens"] == c["cap"])
            v, n, k = decode(row, base, net)
            values[key] = v
            meta.append(
                {
                    "profile": p,
                    "seed": seed,
                    "exposure": key,
                    "tokens": row["tokens"],
                    "capped": row["truncated"],
                    "recognized": n,
                    "distinct": k,
                }
            )
        table, gap = subtract(values, base.index)
        for r in meta:
            r["blank_gap"] = gap
            if r["exposure"] in table:
                length = np.linalg.norm(table[r["exposure"]])
                r["distance"] = length
                r["exceeds_blank"] = length > gap
            reports.append(r)
        by = states.setdefault(p, {})
        assert seed not in by
        by[seed] = table
    assert expected == {z.name for z in (dest / "draws").glob("*.json")}
    return states, pd.DataFrame(reports)


def main(a):
    sources, refs = original_inputs(a.neuron, a.lung)
    from generate import run, snapshot

    sd = snapshot()
    for task in [a.task] if a.task != "both" else ["osteoclast", "basal"]:
        dest = destination(a.lung, task)
        src = sources[task]
        refs[task] = whole.add(task, dest, refs[task])
        schedule = generator(task, src, dest, [])
        plan(task, dest, schedule, sd, refs[task], a.plan and a.write)
        if a.plan:
            continue
        if a.generate:
            subset = set(a.profiles)
            assert subset <= set(refs[task])
            run([dest], a.device, generator(task, src, dest, subset))
            if subset:
                continue
        data, qa = decode_rows(dest, schedule, sd)
        from decisions import evaluate

        evaluate(task, dest, data, qa, refs[task], a.write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("neuron", type=Path)
    p.add_argument("lung", type=Path)
    p.add_argument("task", choices=["osteoclast", "basal", "both"])
    for key in ["write", "plan", "generate"]:
        p.add_argument("--" + key, action="store_true")
    p.add_argument("--device", default="cuda:1")
    p.add_argument("--profiles", nargs="*", default=[])
    args = p.parse_args()
    assert not (args.generate and args.plan) and (args.generate or not args.profiles)
    main(args)
