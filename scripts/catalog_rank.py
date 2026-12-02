"""Verify coverage, rank the complete catalogue and select a prospectively fixed confirmation panel."""
import hashlib
import json

import numpy as np
import pandas as pd

from catalog_infer import READOUTS, identity
from cohorts import RESULTS
from drug_catalog import OUT
from inference_panel import SOURCES


def read_pass(folder,catalog):
    cfg = identity(catalog)
    entries = set(pd.read_csv(OUT/catalog).id)
    records = []
    for path in sorted((OUT/folder).glob("*.json")):
        data = json.loads(path.read_text())
        config = data["config"]
        assert all(config[k]==v for k,v in cfg.items()), path
        sets = [(r["id"],r["source"]) for r in data["rows"]]
        assert len(sets)==len(set(sets)) and set(sets)=={(i,s) for i in config["ids"] for s in SOURCES},path
        records.extend(data["rows"])
    frame=pd.DataFrame(records)
    if len(frame)!=len(entries)*2 or set(frame.id)!=entries or frame.duplicated(["id","source"]).any():
        raise ValueError(f"Partial or duplicate first-pass coverage in {folder}")
    return frame


def pilot_check(full,lib,ref):
    old = pd.read_csv(RESULTS/"inference_drug_panel"/"by_context.csv")
    old = old[old.length.eq("full") & old.signature.isin(READOUTS)]
    inputs = []
    lib=lib.fillna("")
    for n in old.name.unique():
        match = lib[lib.name.eq(n) | lib.fda_labels.map(lambda s:n.upper() in s.split(" | "))]
        if len(match)!=1:
            raise ValueError(f"Ambiguous pilot reference: {n}")
        inputs.append(dict(name=n,id=match.id.item()))
    lookup = pd.DataFrame(inputs)
    ev = old[["source","signature","name","mean_vs_untreated"]].merge(lookup,on="name",validate="many_to_one")
    ev = ev.merge(full[["source","signature","id","margin"]],on=["source","signature","id"],validate="one_to_one")
    exact = ref[ref.id.ne("untreated")].melt(id_vars=["id","source"],value_vars=READOUTS,var_name="signature",value_name="original_prompt")
    ev = ev.merge(exact.rename(columns={"id":"name"}),on=["name","source","signature"],validate="one_to_one")
    checks=[]
    for (src,sig),block in ev.groupby(["source","signature"]):
        assert len(block)==14
        checks.append(dict(source=src,signature=sig,
            catalog_prompt_spearman=block.margin.corr(block.mean_vs_untreated,method="spearman"),
            original_prompt_spearman=block.original_prompt.corr(block.mean_vs_untreated,method="spearman")))
    ev.to_csv(OUT/"pilot_scores.csv",index=False)
    return pd.DataFrame(checks)


def rank():
    lib=pd.read_csv(OUT/"library.csv",keep_default_na=False)
    if lib.id.duplicated().any():
        raise ValueError("Nonunique structure in catalogue")
    scored=pd.concat([read_pass("first_pass","catalog.csv"),read_pass("additional_pass","additional.csv")],ignore_index=True)
    assert not scored.duplicated(["id","source"]).any() and set(scored.id)==set(lib.id)
    assert np.isfinite(scored[list(READOUTS)].values).all()
    ref_data=json.loads((OUT/"reference.json").read_text())
    assert all(ref_data["config"][k]==v for k,v in identity().items())
    refs=pd.DataFrame(ref_data["rows"])
    measured=scored.melt(id_vars=["source","id","plus_gene_mass","minus_gene_mass","top_plus","top_minus"],
                         value_vars=READOUTS,var_name="signature",value_name="score")
    null=refs[refs.id.eq("untreated")].melt(id_vars="source",value_vars=READOUTS,var_name="signature",value_name="untreated")
    measured=measured.merge(null,on=["source","signature"],validate="many_to_one")
    measured["margin"]=measured.score-measured.untreated
    measured["rank"]=measured.groupby(["source","signature"]).margin.rank(ascending=False)
    summary=measured.groupby("id").agg(worst_rank=("rank","max"),mean_rank=("rank","mean"),lowest_margin=("margin","min"))
    ranked=lib.merge(summary,on="id",validate="one_to_one").sort_values(["worst_rank","mean_rank","id"])
    ranked.insert(0,"overall_rank",np.arange(1,len(ranked)+1))
    available=ranked[ranked.fda_listed].copy()
    leads=available.head(6).copy()
    other=available[~available.id.isin(leads.id)].copy()
    other["draw_key"]=other.id.map(lambda i:hashlib.sha256(("osteo-breadth-control-v1/"+i).encode()).hexdigest())
    controls=other.sort_values("draw_key").head(6).copy()
    candidates=pd.concat([leads.assign(group="lead"),controls.assign(group="comparison")],ignore_index=True)
    ranked.to_csv(OUT/"ranking.csv",index=False)
    measured.merge(lib[["id","name"]],on="id",validate="many_to_one").to_csv(OUT/"first_pass_scores.csv",index=False)
    candidates.to_csv(OUT/"confirmation_panel.csv",index=False)
    checks=pilot_check(measured,lib,refs)
    checks.to_csv(OUT/"pilot_calibration.csv",index=False)
    result=dict(scored=len(ranked),us_listed=int(ranked.fda_listed.sum()),genes=ref_data["config"]["genes"],
                above_untreated_in_all_four=int(ranked.lowest_margin.gt(0).sum()),
                calibration_pass=bool(checks.catalog_prompt_spearman.ge(.5).all()),
                leads=leads.name.tolist(),comparisons=controls.name.tolist())
    (OUT/"first_pass_decision.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2));print(checks.round(3).to_string(index=False))


if __name__=="__main__":
    rank()
