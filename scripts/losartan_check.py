"""Challenge the primary screen's first-place drug using the other RNA cohort."""
import argparse
import json

import pandas as pd

from cohorts import RESULTS, ROOT, external_osteoclast, file_hash, osteoclast
from score import signed_genes
from screen import CAP, REVISION, format_prompts, generate, load_model

OUT = RESULTS / "losartan_check"
NAMES = ["losartan", "telmisartan", "omeprazole", "zoledronic acid"]
SEEDS = [71, 89, 107, 131]


def run(device, rescore):
    OUT.mkdir(parents=True, exist_ok=True)
    train_expr, _ = osteoclast()
    expr, meta = external_osteoclast()
    expr = expr[train_expr.columns.intersection(expr.columns)]
    mature = expr.loc[meta["cell type"].eq("OC-like cells")].mean()
    signature = mature - expr.loc[meta["cell type"].eq("PBMC")].mean()
    panel = pd.read_csv(ROOT / "protocols" / "drugs.csv").set_index("name").loc[NAMES].reset_index()
    prompts = format_prompts(mature, panel.to_dict("records"))
    prompt_path = OUT / "prompts.json"
    prompt_path.write_text(json.dumps(prompts, indent=2) + "\n")
    model = None
    scored = []
    for i, seed in enumerate(SEEDS):
        order = NAMES[i:] + NAMES[:i]
        path = OUT / f"seed_{seed}.json"
        settings = dict(seed=seed, order=order, revision=REVISION, cap=CAP,
                        prompts_sha256=file_hash(prompt_path))
        if path.exists():
            payload = json.loads(path.read_text())
            rows = payload["rows"]
            if payload["settings"] != settings or [r["name"] for r in rows] != order:
                raise ValueError("Incompatible existing predictions")
        else:
            if rescore:
                raise FileNotFoundError(path)
            if model is None:
                model, tok = load_model(device)
            rows = generate(model, tok, prompts, order, seed, seed)
            path.with_suffix(".tmp").write_text(json.dumps(dict(settings=settings, rows=rows), indent=2)+"\n")
            path.with_suffix(".tmp").replace(path)
        for pos, row in enumerate(rows):
            signed = signed_genes(row["text"], row["hit_cap"])
            common = signed.index.intersection(signature.index)
            if len(common) < 10:
                raise ValueError("Inadequate prediction coverage")
            scored.append(dict(seed=seed, name=row["name"], position=pos+1, matched=len(common),
                               score=(-signed[common] * signature[common]).mean()))
        print("Scored", seed, flush=True)
    table = pd.DataFrame(scored)
    table["rank"] = table.groupby("seed").score.rank(ascending=False)
    table.to_csv(OUT / "draws.csv", index=False)
    scores = table.pivot(index="seed", columns="name", values="score")
    first = int(table[table.name.eq("losartan")]["rank"].eq(1).sum())
    beats = int(scores.losartan.gt(scores.telmisartan).sum())
    decision = dict(first_of_four=first, ahead_of_telmisartan=beats, draws=4,
                    transferable_first_place=first >= 3 and beats >= 3)
    (OUT / "decision.json").write_text(json.dumps(decision, indent=2)+"\n")
    print(decision)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--rescore", action="store_true")
    args = parser.parse_args()
    run(args.device, args.rescore)
