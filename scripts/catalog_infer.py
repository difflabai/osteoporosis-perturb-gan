"""Run a deterministic sign-conditioned CellGemma gene readout across the complete frozen catalogue."""
import argparse
import gc
import json
import os

import numpy as np
import pandas as pd
import torch

from cohorts import RESULTS, ROOT, file_hash
from drug_catalog import OUT
from inference_panel import SOURCES, prompt_file
from screen import REVISION, load_model

MEASURED = RESULTS/"inference_drug_panel"/"signatures.csv"
PROTOCOL = ROOT/"protocols"/"catalog_screen.md"
READOUTS = ("paired","independent")


def template(source, name, smiles):
    # All mature-cell genes and formatting come from the tested, frozen prompts.
    prompt = json.loads(prompt_file(source).read_text())["untreated_A"]
    marker = "Drug name: none\nDrug SMILES: \nConcentration: 0 uM"
    if prompt.count(marker) != 1:
        raise ValueError("Unknown untreated prompt format")
    if name is None:
        return prompt
    return prompt.replace(marker, f"Drug name: {name}\nDrug SMILES: {smiles}\nConcentration: 1 uM")


class Readout:
    def __init__(self,device,vram_gib=None,host_layers=0):
        self.device = device
        self.model,self.tok = load_model(device,vram_gib,host_layers)
        changes = pd.read_csv(MEASURED,index_col="gene")[list(READOUTS)].dropna()
        vocab = self.tok.get_vocab()
        genes = [g for g in changes.index if g in vocab and self.tok.encode(g,add_special_tokens=False)==[vocab[g]]]
        self.genes = np.asarray(genes)
        self.ids = torch.tensor([vocab[g] for g in genes],device=device)
        self.weights = torch.tensor(changes.loc[genes].values,device=device,dtype=torch.float32)
        signs = [self.tok.encode(s,add_special_tokens=False) for s in ["+","-"]]
        if len({i[0] for i in signs if len(i)==1})!=2:
            raise ValueError("Sign tokens must be distinct single tokens")
        self.signs = torch.tensor(signs,device=device)
        self.gene_count = len(genes)

    @torch.inference_mode()
    def logits(self, prompts):
        inp = self.tok(prompts,return_tensors="pt",padding=True,add_special_tokens=False).to(self.device)
        mask = inp.attention_mask
        mask = torch.cat((mask,torch.ones_like(mask[:,:1])),dim=1).repeat_interleave(2,dim=0)
        signs = self.signs.repeat(len(prompts),1)
        both = torch.cat((inp.input_ids.repeat_interleave(2,dim=0),signs),dim=1)
        out = self.model(input_ids=both,attention_mask=mask,position_ids=(mask.cumsum(-1)-1).clamp_min(0),
                         use_cache=False,logits_to_keep=1)
        return out.logits[:,-1].float()

    def reduce(self, logits):
        relevant = logits.index_select(1,self.ids)
        weight = relevant.softmax(dim=1)
        projected = weight @ self.weights
        scores = .5*(projected[1::2]-projected[::2])
        masses = (relevant.logsumexp(1)-logits.logsumexp(1)).exp()
        strongest = self.genes[weight.topk(3,dim=1).indices.cpu().numpy()]
        if not torch.isfinite(scores).all():
            raise ValueError("Non-finite signed projection")
        return [dict(paired=float(a),independent=float(b),plus_gene_mass=float(masses[i*2]),
                     minus_gene_mass=float(masses[i*2+1]),top_plus=strongest[i*2].tolist(),
                     top_minus=strongest[i*2+1].tolist()) for i,(a,b) in enumerate(scores.cpu().numpy())]

    def score(self,prompts):
        return self.reduce(self.logits(prompts))


def adaptive(model,records,source,batch_size):
    if not records:
        return []
    part = records[:batch_size]
    prompts = [template(source,r["name"],r["smiles"]) for r in part]
    try:
        values = model.score(prompts)
    except torch.OutOfMemoryError:
        if len(part)==1:
            raise
        values = None
    if values is None:
        gc.collect()
        torch.cuda.empty_cache()
        return adaptive(model,records,source,max(1,len(part)//2))
    return [dict(id=r["id"],source=source,**s) for r,s in zip(part,values,strict=True)] + adaptive(model,records[len(part):],source,batch_size)


def identity(catalog="catalog.csv"):
    return dict(method="direct_signed_prefix_v1",catalog=file_hash(OUT/catalog),protocol=file_hash(PROTOCOL),model_revision=REVISION,
                signatures=file_hash(MEASURED),prompts={s:file_hash(prompt_file(s)) for s in SOURCES})


def store(path,config,rows):
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(dict(config=config,rows=rows),allow_nan=False)+"\n")
    tmp.replace(path)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--device",default="cuda:0")
    p.add_argument("--vram-gib",type=float,default=12,help="Process budget in GiB including CUDA overhead")
    p.add_argument("--shard",type=int,choices=(0,1),required=True)
    p.add_argument("--batch",type=int)
    p.add_argument("--additional",action="store_true")
    p.add_argument("--reverse",action="store_true",help="Resume missing chunks from the end when a second GPU assists the same shard")
    a=p.parse_args()
    if a.batch is None:
        a.batch = 5 if a.shard == 0 else 2
    if a.batch<1:
        p.error("batch must be positive")
    catalog="additional.csv" if a.additional else "catalog.csv"
    df=pd.read_csv(OUT/catalog,keep_default_na=False).sort_values("id")
    members=df.iloc[a.shard::2].to_dict("records")
    folder=OUT/("additional_pass" if a.additional else "first_pass")
    folder.mkdir(exist_ok=True)
    common=identity(catalog)
    model=Readout(a.device,a.vram_gib,34 if a.batch>2 else 18)
    if a.shard==0 and not a.additional and not (OUT/"reference.json").exists():
        pilot=pd.read_csv(ROOT/"protocols"/"drugs.csv").to_dict("records")
        base=[dict(id="untreated",name=None,smiles="")]+[dict(id=r["name"],name=r["name"],smiles=r["smiles"]) for r in pilot]
        scores=[r for s in SOURCES for r in adaptive(model,base,s,a.batch)]
        store(OUT/"reference.json",dict(**common,genes=model.gene_count),scores)
    starts=range(0,len(members),16)
    for start in (reversed(starts) if a.reverse else starts):
        chunk=members[start:start+16]
        dest=folder/f"shard{a.shard}_{start:05d}.json"
        config=dict(**common,shard=a.shard,ids=[r["id"] for r in chunk],genes=model.gene_count)
        if dest.exists():
            prev=json.loads(dest.read_text())
            if prev["config"] != config or len(prev["rows"])!=2*len(chunk):
                raise ValueError(f"Incompatible saved batch {dest}")
            continue
        scores=[r for s in SOURCES for r in adaptive(model,chunk,s,a.batch)]
        store(dest,config,scores)
        print(a.shard,start+len(chunk),"/",len(members),flush=True)


if __name__=="__main__":
    main()
