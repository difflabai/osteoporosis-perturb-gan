"""Generate and verify one assay control and nine disease-context dose panels."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from prepare import BONE, HERE, roots, save, verify

TISSUES = ("neuron", "basal", "osteoclast")
SEEDS = (61, 127, 293)


def setup(neuron, lung, write=False):
    """Require the original locked directions, including the same ALZ v17 specification."""
    brain, air = roots(neuron, lung)
    sys.path[:0] = [str(brain / "ephx2"), str(brain), str(brain / "current_v17")]
    import inference
    from generate import SEEDS as current_seeds

    assert SEEDS == current_seeds
    sources, records = inference.project_inputs(lung, BONE.parents[1])
    pd.testing.assert_frame_equal(records, pd.read_csv(brain / "ephx2/inputs.csv"))
    extra = pd.read_csv(brain / "ephx2/independent_inputs.csv")
    for r in extra.itertuples():
        repo = {"basal": lung, "neuron": neuron, "osteoclast": BONE.parents[1]}[
            r.project
        ]
        assert verify(repo / r.file) == r.sha256
    records = records.to_dict("records")
    for r in extra.itertuples():
        records.append(
            {
                "project": r.project,
                "item": "separate",
                "source": r.file,
                "sha256": r.sha256,
            }
        )
    for group, key, base, file in [
        ("basal", "slope", lung, air / "decline/mean_weights.csv"),
        ("basal", "reduced", lung, air / "decline/selection.csv"),
        ("assay", "profile", BONE.parents[1], HERE / "profiles.csv.gz"),
        ("all", "panel", BONE.parents[1], HERE / "panel.csv"),
        ("all", "sampling", neuron, brain / "generate.py"),
        ("all", "decoder", neuron, brain / "score.py"),
        ("all", "references", neuron, brain / "ephx2/inference.py"),
    ]:
        records.append(
            {
                "project": group,
                "item": key,
                "source": str(file.relative_to(base)),
                "sha256": verify(file),
            }
        )
    save("inputs.csv", pd.DataFrame(records), write)
    return {"assay": HERE, **sources}


def schedule(sources, limit):
    from generate import batches

    panel = pd.read_csv(HERE / "panel.csv", dtype=str)

    def generate(_, sd):
        for tissue, folder in sources.items():
            choices = panel.loc[panel.project == tissue].to_dict("records")
            for file, cfg, prompts, base in batches(
                folder, sd, panel=choices, cap=limit
            ):
                assert len(set(cfg["keys"])) == 10 and len(prompts) == 10
                assert (
                    hashlib.sha256(json.dumps(prompts).encode()).hexdigest()
                    == cfg["prompt_sha256"]
                )
                yield tissue + "-" + file, {**cfg, "project": tissue}, prompts, base

    return generate


def prompts(sources, sd, write):
    overview = []
    coverage = []
    for name, c, prompts, base in schedule(sources, 320)(HERE, sd):
        loc, profile = c["project"], c["profile"]
        overview.append(
            {
                "file": name,
                "project": loc,
                "profile": profile,
                "seed": c["seed"],
                "rows": len(prompts),
                "genes": len(base),
                "hash": c["prompt_sha256"],
            }
        )
        if c["seed"] == SEEDS[0]:
            source = prompts[0].split("\nSource: ")[1].split("\n")[0].split()
            mean = (
                prompts[0].split("\nMean Global prediction: ")[1].split("\n")[0].split()
            )
            assert len(source) == len(mean) == 1000
            for k in ["ESR1", "ESR2", "GPER1", "TNFRSF11B", "RUNX2", "ELF3", "MAPT"]:
                coverage.append(
                    {
                        "project": loc,
                        "profile": profile,
                        "symbol": k,
                        "present": k in base,
                        "source_rank": source.index(k) + 1 if k in source else np.nan,
                        "mean_rank": mean.index(k) + 1 if k in mean else np.nan,
                    }
                )
    assert len({r["file"] for r in overview}) == len(overview) == 30
    save("prompts.csv", pd.DataFrame(overview), write)
    save("coverage.csv", pd.DataFrame(coverage), write)
    return pd.DataFrame(overview)


def token_score(row, symbols):
    """Sign times inverse square-root rank per direction, averaging exact duplicate mentions."""
    tokens = row["text"].split()
    if row["truncated"] and tokens and not row["text"][-1].isspace():
        tokens.pop()
    out = np.zeros(len(symbols))
    count = np.zeros(len(symbols), int)
    for sign, value in [("+", 1), ("-", -1)]:
        genes = [
            w[1:].upper()
            for w in tokens
            if w.startswith(sign) and w[1:].upper() in symbols
        ]
        idx = symbols.get_indexer(genes)
        np.add.at(out, idx, value / np.sqrt(np.arange(1, len(idx) + 1)))
        np.add.at(count, idx, 1)
    return out / np.maximum(count, 1)


def subtract(rows, features):
    diff = rows["blank1"] - rows["blank2"]
    avg = (rows["blank1"] + rows["blank2"]) / 2
    m = {k: v - avg for k, v in rows.items() if not k.startswith("blank")}
    assert len(m) == 8
    return pd.DataFrame(m, index=features).sort_index(axis=1), np.linalg.norm(diff)


@torch.inference_mode()
def decode_all(sources, sd, large):
    from score import decode, decoder

    torch.set_num_threads(1)
    net = decoder(sd)
    dest = HERE / ("extended" if large else "short")
    samples = {}
    ranks = {}
    info = []
    files = set()
    for file, cfg, _, base in schedule(sources, 8192 if large else 320)(dest, sd):
        tissue, p, seed = cfg["project"], cfg["profile"], cfg["seed"]
        path = dest / "draws" / file
        files.add(path)
        raw = json.loads(path.read_text())
        start = json.loads((HERE / "short/draws" / file).read_text())
        assert raw["config"] == cfg and start["config"] == {**cfg, "cap": 320}
        values = {}
        rank = {}
        sub = []
        for key, line, small in zip(
            cfg["keys"], raw["rows"], start["rows"], strict=True
        ):
            assert line["truncated"] == (line["tokens"] == cfg["cap"])
            v, n, k = decode(line, base, net)
            values[key] = v
            if tissue == "assay":
                rank[key] = token_score(line, base.index)
            sub.append(
                {
                    "project": tissue,
                    "profile": p,
                    "seed": seed,
                    "exposure": key,
                    "tokens": line["tokens"],
                    "capped": line["truncated"],
                    "prefix": line["text"].startswith(small["text"].rstrip("�")),
                    "recognized": n,
                    "distinct": k,
                }
            )
        x, span = subtract(values, base.index)
        for row in sub:
            row["blank_distance"] = span
            if row["exposure"] in x:
                row["distance_from_center"] = np.linalg.norm(x[row["exposure"]])
        info.extend(sub)
        loc = samples.setdefault(tissue, {}).setdefault(p, {})
        assert seed not in loc
        loc[seed] = x
        if tissue == "assay":
            ranks[seed] = subtract(rank, base.index)[0]
    assert files == set((dest / "draws").glob("*.json")) and len(files) == 30
    assert set(ranks) == set(SEEDS) and len(info) == 300
    return samples, ranks, pd.DataFrame(info)


def main(args):
    sources = setup(args.neuron, args.lung, args.write)
    from generate import run, snapshot

    sd = snapshot()
    table = prompts(sources, sd, args.write)
    print(
        table.groupby("project").agg(
            {"profile": "nunique", "rows": "sum", "genes": "mean"}
        ),
        flush=True,
    )
    if args.plan:
        return
    dest = HERE / ("extended" if args.long else "short")
    dest.mkdir(exist_ok=True)
    if args.generate:
        run([dest], args.device, schedule(sources, 8192 if args.long else 320))
    samples, ranks, info = decode_all(sources, sd, args.long)
    from priority import evaluate

    evaluate(dest, samples, ranks, info, sources, args.write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("neuron", type=Path)
    p.add_argument("lung", type=Path)
    p.add_argument("--device", default="cuda:0")
    for key in ["long", "generate", "write", "plan"]:
        p.add_argument("--" + key, action="store_true")
    main(p.parse_args())
