"""Independently check registry membership, model coverage, ranking and confirmation from the saved files."""
import hashlib
import json

import numpy as np
import pandas as pd

from catalog_confirm import SEEDS, SHAM
from catalog_infer import READOUTS, template
from cohorts import RESULTS, ROOT, file_hash
from drug_catalog import OUT
from inference_panel import SOURCES, prompt_file
from score import signed_genes


def coverage():
    library=pd.read_csv(OUT/"library.csv",keep_default_na=False)
    cfg=json.loads((OUT/"library_coverage.json").read_text())
    assert cfg["catalog_sha256"]==file_hash(OUT/"library.csv")
    assert library.id.is_unique and not library.smiles.str.contains("*",regex=False).any()
    assert cfg["unique_search_structures"]==len(library) and cfg["with_active_us_label"]==library.fda_listed.sum()
    assert set(library.id)==set(pd.read_csv(OUT/"catalog.csv").id)|set(pd.read_csv(OUT/"additional.csv").id)
    registry=pd.read_csv(OUT/"fda_final.csv",keep_default_na=False)
    us=set(registry.loc[registry.id.ne(""),"id"])
    assert us==set(library.loc[library.fda_listed,"id"])
    listings=pd.read_csv(OUT/"us_listings.csv",keep_default_na=False)
    assert listings.id.is_unique and set(listings.id)==us and listings.active_product_listings.gt(0).all()
    fully=registry.assign(matched=registry.id.ne("")).groupby("ingredient_label").matched.all()
    assert len(fully)==cfg["orange_book_active_ingredient_labels"] and fully.sum()==cfg["fda_labels_fully_mapped"]
    ch=pd.read_csv(OUT/"chembl_final.csv",keep_default_na=False)
    assert ch.chembl_id.is_unique and len(ch)==cfg["chembl_phase4_records"]
    assert set(ch.loc[ch.disposition.eq("included"),"id"]).issubset(set(library.id))
    for s in SOURCES:
        prompts=json.loads(prompt_file(s).read_text())
        for row in pd.read_csv(ROOT/"protocols"/"drugs.csv").itertuples():
            assert template(s,row.name,row.smiles)==prompts[row.name]
        assert template(s,None,"")==prompts["untreated_A"]==prompts["untreated_B"]
    return library


def selections(library):
    scored=pd.read_csv(OUT/"first_pass_scores.csv")
    assert len(scored)==4*len(library) and not scored.duplicated(["id","source","signature"]).any()
    assert np.isfinite(scored[["margin","score","plus_gene_mass","minus_gene_mass"]].values).all()
    np.testing.assert_allclose(scored.score-scored.untreated,scored.margin,atol=1e-12)
    table=scored.pivot(index="id",columns=["source","signature"],values="score").rank(ascending=False)
    ids=pd.DataFrame(dict(worst=table.max(axis=1),avg=table.mean(axis=1))).reset_index().sort_values(["worst","avg","id"])
    assert ids.id.tolist()==pd.read_csv(OUT/"ranking.csv").id.tolist()
    standard=ids[ids.id.isin(library.loc[library.fda_listed,"id"])]
    shortlist=standard.id.iloc[:6].tolist()
    remaining=set(standard.id)-set(shortlist)
    comparisons=sorted(remaining,key=lambda k:hashlib.sha256(f"osteo-breadth-control-v1/{k}".encode()).hexdigest())[:6]
    panel=pd.read_csv(OUT/"confirmation_panel.csv")
    assert panel.id.tolist()==shortlist+comparisons
    pilot=pd.read_csv(OUT/"pilot_scores.csv")
    assert len(pilot)==56 and not pilot.duplicated(["source","signature","name"]).any()
    calibration=pd.read_csv(OUT/"pilot_calibration.csv").set_index(["source","signature"])
    for key,cell in pilot.groupby(["source","signature"]):
        assert len(cell)==14
        for column,saved in [("margin","catalog_prompt_spearman"),("original_prompt","original_prompt_spearman")]:
            correlation=cell[column].rank().corr(cell.mean_vs_untreated.rank())
            np.testing.assert_allclose(correlation,calibration.loc[key,saved],atol=1e-12)
    result=json.loads((OUT/"first_pass_decision.json").read_text())
    assert result["scored"]==len(library) and result["us_listed"]==len(standard)
    assert result["calibration_pass"]==bool(calibration.catalog_prompt_spearman.ge(.5).all())
    return panel


def confirmation(panel):
    sig=pd.read_csv(RESULTS/"inference_drug_panel"/"signatures.csv",index_col="gene").dropna(subset=list(READOUTS))
    saved=pd.read_csv(OUT/"confirmation_draws.csv").set_index(["source","signature","seed","batch","id"])
    generated=0
    for path in sorted((OUT/"confirmation").glob("*.json")):
        raw=json.loads(path.read_text());cfg=raw["settings"];names=cfg["names"]
        assert len(set(names)&set(SHAM))==2
        for group in ["lead","comparison"]:
            assert len(set(panel.loc[panel.group.eq(group),"id"])&set(names))==3
        for r in raw["rows"]:
            generated+=1
            genes=signed_genes(r["text"],r["hit_cap"]); overlap=sig.index.intersection(genes.index)
            for k in READOUTS:
                x=-(sig.loc[overlap,k]*genes.loc[overlap]).mean()
                y=saved.loc[(cfg["source"],k,cfg["seed"],cfg["batch"],r["name"])]
                assert y.matched==len(overlap)
                np.testing.assert_allclose(y.score,x,atol=1e-12)
    assert generated==256 and len(saved)==512
    saved=saved.reset_index()
    pool=[]
    for (source,signature,seed,batch),cell in saved.groupby(["source","signature","seed","batch"]):
        null=cell[cell.id.isin(SHAM)].score
        assert len(null)==2
        np.testing.assert_allclose(cell.score-null.mean(),cell.margin,atol=1e-12)
        pool.append(cell[~cell.id.isin(SHAM)])
    f=pd.concat(pool)
    for (_,drug),chunk in f.drop_duplicates(["source","id","seed"]).groupby(["source","id"]):
        assert sorted(chunk.slot)==list(range(1,9))
    checks=[];stable=True
    for _,group in f.groupby(["source","signature"]):
        p=group.pivot(index="id",columns="seed",values="margin")
        checks.append(pd.DataFrame(dict(rank=p.mean(axis=1).rank(ascending=False),
                                        wins=p.gt(0).sum(axis=1),margin=p.mean(axis=1))))
        stable &= p[list(SEEDS[:4])].mean(axis=1).corr(p[list(SEEDS[4:])].mean(axis=1),method="spearman")>=.5
    rule=pd.concat(checks).groupby(level="id").agg(worst=("rank","max"),mean=("rank","mean"),wins=("wins","min"),margin=("margin","min")).reset_index()
    rule=rule.sort_values(["worst","mean","id"]).merge(panel[["id","name","group"]],on="id",validate="one_to_one")
    rule=rule[rule.worst.le(3)&rule.wins.ge(6)&rule.margin.gt(0)&stable&(saved.matched.min()>=10)]
    decision=json.loads((OUT/"decision.json").read_text())
    assert decision["assay_shortlist"]==rule.loc[rule.group.eq("lead"),"name"].head(2).tolist()
    assert decision["qualifying_comparisons"]==rule.loc[rule.group.eq("comparison"),"name"].tolist()
    print("Verified both source registries, every saved first-pass score's rank, all 256 full predictions and the shortlist.")


if __name__=="__main__":
    confirmation(selections(coverage()))
