"""Full CellGemma generation for the broad screen's leads and score-independent comparison drugs."""
import argparse
import json

import numpy as np
import pandas as pd

from catalog_infer import MEASURED, PROTOCOL, READOUTS, template
from cohorts import file_hash
from drug_catalog import OUT
from inference_panel import SOURCES
from screen import REVISION, generate, load_model
from score import signed_genes
from score_inference_panel import project

SEEDS=(401,419,431,443,457,463,479,487)
SHAM=("untreated_1","untreated_2","untreated_3","untreated_4")
FOLDER=OUT/"confirmation"


def names_for(panel,seed,batch):
    leads=panel.loc[panel.group.eq("lead"),"id"].to_list()
    others=panel.loc[panel.group.eq("comparison"),"id"].to_list()
    assert len(leads)==len(others)==6
    step=SEEDS.index(seed)
    assignment=(batch+step)%2
    ids=[(leads if (j+assignment)%2==0 else others)[j] for j in range(6)]
    names=[SHAM[2*assignment], *ids[:3], SHAM[2*assignment+1], *ids[3:]]
    return names[step:]+names[:step]


def settings(panel,source,seed,batch):
    return dict(names=names_for(panel,seed,batch),source=source,seed=seed,batch=batch,
                draw_seed=seed+batch*1000,cap=512,temp=.7,revision=REVISION,protocol=file_hash(PROTOCOL),
                panel=file_hash(OUT/"confirmation_panel.csv"))


def batch_path(source,seed,batch):
    return FOLDER/f"{source}_{seed}_{batch}.json"


def rows_from(cfg):
    d=json.loads(batch_path(cfg["source"],cfg["seed"],cfg["batch"]).read_text())
    assert d["settings"]==cfg and [r["name"] for r in d["rows"]]==cfg["names"]
    assert all(r["seed"]==cfg["seed"] and 0<r["n_tokens"]<=512 for r in d["rows"])
    return d["rows"]


def generation(panel,seeds,device,vram_gib):
    FOLDER.mkdir(exist_ok=True)
    model=tok=None
    for seed in seeds:
        for source in SOURCES:
            prompts={r.id:template(source,r["name"],r.smiles) for _,r in panel.iterrows()}
            prompts.update(dict.fromkeys(SHAM,template(source,None,"")))
            for batch in (0,1):
                cfg=settings(panel,source,seed,batch)
                path=batch_path(source,seed,batch)
                if path.exists():
                    rows_from(cfg)
                    continue
                if model is None:
                    model,tok=load_model(device,vram_gib)
                    model.generation_config.prefill_chunk_size=128
                rows=generate(model,tok,prompts,cfg["names"],seed,cfg["draw_seed"],cap=512)
                tmp=path.with_suffix(".tmp")
                tmp.write_text(json.dumps(dict(settings=cfg,rows=rows),indent=2)+"\n")
                tmp.replace(path)
                print(source,seed,batch,flush=True)


def score(panel):
    signatures=pd.read_csv(MEASURED,index_col="gene")
    rows=[]
    for seed in SEEDS:
        for source in SOURCES:
            for batch in (0,1):
                cfg=settings(panel,source,seed,batch)
                for pos,r in enumerate(rows_from(cfg)):
                    signed=signed_genes(r["text"],r["hit_cap"])
                    for sig in READOUTS:
                        values=project(signed,signatures[sig].dropna())
                        rows.append(dict(source=source,signature=sig,seed=seed,batch=batch,slot=pos+1,id=r["name"],
                                         matched=len(values),score=values.sum(),tokens=r["n_tokens"]))
    key=["source","signature","seed","batch"]
    df=pd.DataFrame(rows)
    sham=df[df.id.isin(SHAM)].groupby(key).score.agg(["size","mean"])
    assert sham["size"].eq(2).all()
    df=df.join(sham["mean"].rename("untreated"),on=key,validate="many_to_one")
    df["margin"]=df.score-df.untreated
    actual=df[~df.id.isin(SHAM)].copy()
    actual["win"]=actual.margin.gt(0)
    assert len(actual)==12*2*2*8 and len(df)==512
    means=actual.groupby(["source","signature","id"]).agg(margin=("margin","mean"),wins=("win","sum")).reset_index()
    means["rank"]=means.groupby(["source","signature"]).margin.rank(ascending=False)
    rel=[]
    for (s,k),cell in actual.groupby(["source","signature"]):
        by_seed=cell.pivot(index="id",columns="seed",values="margin")
        rel.append(dict(source=s,signature=k,rho=by_seed[list(SEEDS[:4])].mean(axis=1).corr(
            by_seed[list(SEEDS[4:])].mean(axis=1),method="spearman")))
    rel=pd.DataFrame(rel)
    decisions=means.groupby("id").agg(worst_rank=("rank","max"),mean_rank=("rank","mean"),
                                      min_margin=("margin","min"),min_wins=("wins","min")).reset_index()
    decisions=decisions.merge(panel[["id","name","group","overall_rank"]],on="id",validate="one_to_one")
    decides=decisions.sort_values(["worst_rank","mean_rank","id"]).copy()
    reliable=bool(rel.rho.ge(.50).all())
    adequate=bool(df.matched.min()>=10)
    decides["qualifies"]=decides.worst_rank.le(3)&decides.min_wins.ge(6)&decides.min_margin.gt(0)&reliable&adequate
    first=decides[decides.qualifies & decides.group.eq("lead")].head(2)
    comparison=decides[decides.qualifies & decides.group.eq("comparison")]
    result=dict(assay_shortlist=first.name.tolist(),qualifying_comparisons=comparison.name.tolist(),
                reliable=reliable,coverage=adequate,min_matches=int(df.matched.min()),
                split_half_min=float(rel.rho.min()),predictions=len(df)//2)
    df.to_csv(OUT/"confirmation_draws.csv",index=False)
    by_context=means.merge(panel[["id","name","group"]],on="id",validate="many_to_one")
    by_context.to_csv(OUT/"confirmation_by_context.csv",index=False)
    by_group=by_context.groupby(["source","signature","group"]).agg(
        drugs=("id","size"),mean_rank=("rank","mean"),median_margin=("margin","median"),
        positive_drugs=("margin",lambda margins: int(margins.gt(0).sum())),
        wins_in_48_draws=("wins","sum"))
    by_group.to_csv(OUT/"confirmation_groups.csv")
    rel.to_csv(OUT/"confirmation_repeatability.csv",index=False)
    decides.to_csv(OUT/"confirmation_ranking.csv",index=False)
    (OUT/"decision.json").write_text(json.dumps(result,indent=2)+"\n")
    print(decides.round(3).to_string(index=False));print(result)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["generate","score"])
    p.add_argument("--seeds",type=int,choices=SEEDS,nargs="+",default=list(SEEDS))
    p.add_argument("--device",default="cuda:0")
    p.add_argument("--vram-gib",type=float,default=12,help="Process budget in GiB including CUDA overhead")
    a=p.parse_args()
    panel=pd.read_csv(OUT/"confirmation_panel.csv",keep_default_na=False)
    if a.action=="generate":
        generation(panel,a.seeds,a.device,a.vram_gib)
    else:
        score(panel)
