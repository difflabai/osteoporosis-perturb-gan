"""Run paired CellGemma inference on the frozen marketed-drug panel."""
import argparse
import json
from random import Random

import pandas as pd
import torch

from cohorts import RESULTS, ROOT, external_osteoclast, file_hash, osteoclast
from screen import REVISION, format_prompts, generate, load_model


OUT = RESULTS / "inference_drug_panel"
PANEL = ROOT / "protocols" / "drugs.csv"
PROTOCOL = ROOT / "protocols" / "inference_drug_panel.md"
SEEDS = (211, 223, 227, 229, 233, 239, 241, 251)
SOURCES = ("day9", "oc_like")
CONTROLS = ("untreated_A", "untreated_B")
CAP = 512
PREFIX = 256
BATCH = 8


def drugs():
    return pd.read_csv(PANEL, usecols=["name", "smiles"]).to_dict("records")


def order(seed):
    names = [drug["name"] for drug in drugs()]
    Random(1901).shuffle(names)
    names = [CONTROLS[0], *names[:7], CONTROLS[1], *names[7:]]
    step = SEEDS.index(seed)
    offset = (step + 8 * (step % 2)) % len(names)
    return names[offset:] + names[:offset]


def prompts():
    discovery, meta = osteoclast()
    independent, labels = external_osteoclast()
    shared = discovery.columns.intersection(independent.columns)
    means = dict(day9=discovery.loc[meta.day.eq(9)].mean(),
                 oc_like=independent.loc[labels["cell type"].eq("OC-like cells"), shared].mean())
    all_prompts = {}
    for source, mean in means.items():
        result = format_prompts(mean, drugs())
        archive = RESULTS / ("prompts.json" if source == "day9" else "losartan_check/prompts.json")
        for name, prompt in json.loads(archive.read_text()).items():
            if prompt != result[name]:
                raise ValueError(f"Prompt differs from the archived {source} source for {name}")
        untreated = format_prompts(mean, [dict(name="none", smiles="")])["none"]
        untreated = untreated.replace("Concentration: 1 uM", "Concentration: 0 uM")
        result.update(dict.fromkeys(CONTROLS, untreated))
        all_prompts[source] = result
    return all_prompts


def prompt_file(source):
    return OUT / f"prompts_{source}.json"


def outputs(source, seed, batch):
    return OUT / "generations" / f"{source}_{seed}_{batch}.json"


def settings(source, seed, batch):
    return dict(source=source, seed=seed, batch=batch, draw_seed=seed+1000*batch,
                names=order(seed)[BATCH*batch:BATCH*(batch+1)], batch_size=BATCH,
                cap=CAP, prefix=PREFIX, temperature=.7, revision=REVISION,
                panel_sha256=file_hash(PANEL), protocol_sha256=file_hash(PROTOCOL),
                prompts_sha256=file_hash(prompt_file(source)))


def read_batch(path, cfg):
    payload = json.loads(path.read_text())
    rows = payload["rows"]
    if payload["settings"] != cfg or [r["name"] for r in rows] != cfg["names"]:
        raise ValueError(f"Incompatible batch at {path}")
    for row in rows:
        if row["seed"] != cfg["seed"] or not 0 < row["n_tokens"] <= CAP or "prefix_text" not in row:
            raise ValueError(f"Incomplete prediction at {path}")
    return rows


def prepare():
    (OUT / "generations").mkdir(parents=True, exist_ok=True)
    for source, values in prompts().items():
        path = prompt_file(source)
        content = json.dumps(values, indent=2) + "\n"
        if path.exists() and path.read_text() != content:
            raise ValueError(f"Prompts changed: {path}")
        if not path.exists():
            path.write_text(content)


def run(device, seeds):
    model = tok = None
    for seed in seeds:
        for source in SOURCES:
            source_prompts = json.loads(prompt_file(source).read_text())
            for batch in range(2):
                cfg = settings(source, seed, batch)
                path = outputs(source, seed, batch)
                if path.exists():
                    read_batch(path, cfg)
                    continue
                if model is None:
                    model, tok = load_model(device)
                rows = generate(model, tok, source_prompts, cfg["names"], seed, cfg["draw_seed"],
                                cap=CAP, prefix_tokens=PREFIX)
                payload = dict(settings=cfg, device=torch.cuda.get_device_name(device),
                               torch_version=str(torch.__version__), rows=rows)
                tmp = path.with_suffix(".tmp")
                tmp.write_text(json.dumps(payload, indent=2) + "\n")
                tmp.replace(path)
                print(source, seed, batch, "saved", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "generate"))
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--seeds", type=int, choices=SEEDS, nargs="+", default=list(SEEDS))
    a = parser.parse_args()
    if a.action == "prepare":
        prepare()
    else:
        run(a.device, a.seeds)
