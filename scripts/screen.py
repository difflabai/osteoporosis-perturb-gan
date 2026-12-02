"""Generate and retain CellGemma drug-specific residual predictions."""
import argparse
import csv
import json

import torch
from huggingface_hub import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

from cohorts import ROOT, RESULTS, file_hash, osteoclast

MODEL = "google/cellgemma-e4b"
REVISION = "6212145e0131d3744171739ea5232afc6aaa7c76"
PREAMBLE = ("Examine how the single-cell sample, captured in 'Source:', responds "
            "transcriptionally to the perturbation under the stated experimental "
            "conditions. You are given the dataset-wide average prediction in 'Mean "
            "Global prediction:' and you need to predict the residual from that mean "
            "to the true final expression.")
SEEDS = (11, 29)
CAP = 256


def format_prompts(source, drugs):
    source = source.sort_values(ascending=False, kind="stable")
    genes = " ".join(source[source > 0].index[:1000])
    prompts = {}
    for drug in drugs:
        prompt = (f"{PREAMBLE}\n\nDrug name: {drug['name']}\nDrug SMILES: {drug['smiles']}\n"
                  f"Concentration: 1 uM\n\nSource: {genes}\n\nMean Global prediction: {genes}\nTarget: ")
        prompts[drug["name"]] = f"<bos><|turn>user\n{prompt}<turn|>\n<|turn>model\n"
    return prompts


def load_model(device):
    snapshot = snapshot_download(MODEL, revision=REVISION,
                                 allow_patterns=["config.json", "model*.safetensors*", "tokenizer*.json", "generation_config.json"])
    tok = AutoTokenizer.from_pretrained(snapshot, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(snapshot, dtype=torch.bfloat16, use_kernels=False, device_map={"": device}).eval()
    print("Loaded CellGemma", flush=True)
    return model, tok


def generate(model, tok, prompts, names, seed, draw_seed, *, cap=CAP, prefix_tokens=None):
    inputs = tok([prompts[name] for name in names], return_tensors="pt",
                 add_special_tokens=False, padding=True).to(model.device)
    torch.manual_seed(draw_seed)
    with torch.inference_mode():
        ids = model.generate(**inputs, max_new_tokens=cap, do_sample=True, temperature=0.7,
                             pad_token_id=tok.pad_token_id,
                             eos_token_id=[tok.eos_token_id, tok.convert_tokens_to_ids("<turn|>")])
    rows = []
    for name, seq in zip(names, ids[:, inputs.input_ids.shape[1]:].tolist()):
        stops = {tok.eos_token_id, tok.convert_tokens_to_ids("<turn|>"), tok.pad_token_id}
        length = next((i for i, t in enumerate(seq) if t in stops), len(seq))
        rows.append(dict(name=name, seed=seed, text=tok.decode(seq[:length], skip_special_tokens=True),
                         n_tokens=length, hit_cap=length == cap))
        if prefix_tokens is not None:
            stop = min(length, prefix_tokens)
            rows[-1].update(prefix_text=tok.decode(seq[:stop], skip_special_tokens=True),
                            prefix_truncated=length > stop or length == cap)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--batch-size", type=int, default=4)
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("batch size must be positive")
    RESULTS.mkdir(exist_ok=True, parents=True)
    expr, meta = osteoclast()
    source = expr.loc[meta.day.eq(9)].mean()
    panel = ROOT / "protocols" / "drugs.csv"
    with panel.open() as f:
        drugs = list(csv.DictReader(f))
    prompts = format_prompts(source, drugs)
    (RESULTS / "prompts.json").write_text(json.dumps(prompts, indent=2) + "\n")
    model, tok = load_model(args.device)
    settings = dict(revision=REVISION, panel_sha256=file_hash(panel), max_tokens=CAP,
                    temp=0.7, batch_size=args.batch_size, prompts_sha256=file_hash(RESULTS / "prompts.json"))
    output = RESULTS / "generations"
    output.mkdir(exist_ok=True)
    for seed in SEEDS:
        for begin in range(0, len(drugs), args.batch_size):
            batch = drugs[begin:begin+args.batch_size]
            path = output / f"seed{seed}_batch{begin:03}.json"
            names = [drug["name"] for drug in batch]
            if path.is_file():
                prev = json.loads(path.read_text())
                if prev["settings"] != settings or [row["name"] for row in prev["rows"]] != names:
                    raise ValueError(f"Existing incompatible generation: {path}")
                continue
            rows = generate(model, tok, prompts, names, seed, seed + begin)
            path.with_suffix(".tmp").write_text(json.dumps(dict(settings=settings, rows=rows), indent=2)+"\n")
            path.with_suffix(".tmp").replace(path)
            print(f"Completed seed {seed}, drugs {names}", flush=True)


if __name__ == "__main__":
    main()
