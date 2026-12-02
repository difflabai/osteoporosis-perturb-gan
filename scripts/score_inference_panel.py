"""Cross-score CellGemma draws against two measured and one neural maturation contrasts."""
import json
from itertools import combinations

import numpy as np
import pandas as pd
import torch
from torch import nn

from cohorts import RESULTS, SEEDS as TRAIN_SEEDS, external_osteoclast, osteoclast, paired_signature
from inference_panel import CONTROLS, OUT, SEEDS, SOURCES, drugs, outputs, read_batch, settings
from score import signed_genes
from train import day_inputs

OBSERVED = ("paired", "independent")
NEURAL = "network"
KEY = ["source", "signature", "length", "seed"]
CELL = ["source", "signature"]


def contrasts():
    discovery, meta = osteoclast()
    other, labels = external_osteoclast()
    common = discovery.columns.intersection(other.columns)
    paired, _ = paired_signature(discovery[common], meta)
    cells = labels["cell type"].eq("OC-like cells")
    assert cells.sum() == 8 and (~cells).sum() == 8
    independent = other.loc[cells, common].mean() - other.loc[~cells, common].mean()
    folds = []
    for donor in sorted(meta.donor.unique()):
        fits = []
        for seed in TRAIN_SEEDS:
            path = RESULTS / "long_training" / "maturation" / f"donor_{donor}" / f"tanh_{seed}.pt"
            state = torch.load(path, map_location="cpu", weights_only=True)
            assert state["optimizer_steps"] == 20000 and set(state["training_ids"]) == set(meta[meta.donor.ne(donor)].index)
            net = nn.Sequential(nn.Linear(4,12), nn.Tanh(), nn.Linear(12,512))
            net.load_state_dict(state["state"])
            with torch.no_grad():
                early, late = net(day_inputs([0,9]))
            fits.append(pd.Series((late-early).numpy(), index=state["genes"]))
        folds.append(pd.concat(fits, axis=1).mean(axis=1))
    panel = pd.concat(folds, axis=1)
    stable = panel.loc[panel.count(axis=1).ge(6)].mean(axis=1)
    return {"paired": paired, "independent": independent, NEURAL: stable.loc[stable.index.intersection(common)]}


def project(signed, signature):
    common = signed.index.intersection(signature.index)
    if not len(common):
        raise ValueError("No predicted genes in the chosen signature")
    return -signed[common]*signature[common]/len(common)


def read_scores(sigs):
    scores, contributions = [], []
    for seed in SEEDS:
        for source in SOURCES:
            for batch in (0,1):
                rows = read_batch(outputs(source, seed, batch), settings(source, seed, batch))
                for slot, r in enumerate(rows):
                    signed_text = (("full",r["text"],r["hit_cap"]), ("prefix",r["prefix_text"],r["prefix_truncated"]))
                    for length, text, truncated in signed_text:
                        signed = signed_genes(text, truncated)
                        for kind, signature in sigs.items():
                            part = project(signed, signature)
                            scores.append(dict(source=source, signature=kind, length=length, seed=seed,
                                               name=r["name"], batch=batch, position=slot+1, matched=len(part),
                                               signed_genes=len(signed), hit_cap=truncated,
                                               tokens=r["n_tokens"] if length=="full" else min(256,r["n_tokens"]),
                                               score=part.sum()))
                            if length == "full" and kind in OBSERVED:
                                contributions.append(pd.DataFrame(dict(source=source, signature=kind, seed=seed,
                                                                       name=r["name"], gene=part.index, part=part.values,
                                                                       direction=signed.loc[part.index].values)))
    return pd.DataFrame(scores), pd.concat(contributions, ignore_index=True)


def compare(frame):
    untreated = frame[frame.name.isin(CONTROLS)].pivot(index=KEY, columns="name", values="score")
    untreated["untreated_mean"] = untreated.mean(axis=1)
    untreated["absolute_gap"] = (untreated[CONTROLS[0]] - untreated[CONTROLS[1]]).abs()
    frame = frame.join(untreated.untreated_mean, on=KEY, validate="many_to_one")
    frame["vs_untreated"] = frame.score - frame.untreated_mean
    compounds = frame[~frame.name.isin(CONTROLS)].copy()
    compounds["above"] = compounds.vs_untreated.gt(0)
    summary = compounds.groupby(CELL+["length","name"]).agg(
        mean_score=("score","mean"), mean_vs_untreated=("vs_untreated","mean"),
        wins=("above","sum"), minimum_matches=("matched","min")).reset_index()
    summary["rank"] = summary.groupby(CELL+["length"]).mean_vs_untreated.rank(ascending=False)
    return frame, untreated, summary


def decide(frame, summary):
    primary = summary[summary.signature.isin(OBSERVED) & summary.length.eq("full")].copy()
    worst = primary.groupby("name").agg(worst_rank=("rank","max"), mean_rank=("rank","mean"),
                                        minimum_wins=("wins","min"), minimum_margin=("mean_vs_untreated","min"))
    raw = frame[frame.signature.isin(OBSERVED) & frame.length.eq("full")]
    repeat = []
    for key, cell in raw.groupby(CELL):
        block = cell[~cell.name.isin(CONTROLS)]
        matrix = block.pivot(index="name", columns="seed", values="vs_untreated")
        first = matrix[list(SEEDS[:4])].mean(axis=1)
        last = matrix[list(SEEDS[4:])].mean(axis=1)
        repeat.append(dict(source=key[0], signature=key[1], first_last_spearman=first.corr(last,method="spearman"),
                           min_matched_genes=int(cell.matched.min())))
    stability = pd.DataFrame(repeat)
    coverage = bool(stability.min_matched_genes.ge(10).all())
    repeatable = bool(stability.first_last_spearman.ge(.50).all())
    worst["top_three_everywhere"] = worst.worst_rank.le(3)
    worst["beats_untreated_everywhere"] = worst.minimum_wins.ge(6)
    worst["passes"] = worst.top_three_everywhere & worst.beats_untreated_everywhere & coverage & repeatable
    worst = worst.reset_index().sort_values(["worst_rank","mean_rank","name"])
    chosen = worst.loc[worst.passes, "name"].head(2).tolist()
    decision = dict(eligible=worst.loc[worst.passes,"name"].tolist(), assay_shortlist=chosen,
                    sufficient_coverage=coverage, repeatable_in_every_combination=repeatable,
                    min_full_matches=int(stability.min_matched_genes.min()), minimum_reliability=float(stability.first_last_spearman.min()),
                    profile_count=2, observed_signatures=2, seeds=list(SEEDS), total_predictions=len(SEEDS)*len(SOURCES)*(len(drugs())+len(CONTROLS)))
    return worst, stability, decision


def gene_drivers(parts, summary, signatures):
    # Absent predicted genes contribute exactly zero to the projection of this draw.
    avg = parts.groupby(CELL+["name","gene"]).part.sum()/len(SEEDS)
    wide = avg.unstack(["source","signature","gene"]).fillna(0)
    adjusted = wide.drop(index=list(CONTROLS)) - wide.loc[list(CONTROLS)].mean(axis=0)
    top = []
    for (source,kind), table in adjusted.T.groupby(level=CELL):
        expected = summary.query("source==@source and signature==@kind and length=='full'").set_index("name")
        np.testing.assert_allclose(table.sum().sort_index(), expected.mean_vs_untreated.sort_index(), atol=1e-12)
        for name in table.columns:
            series = table[name].droplevel(CELL)
            for gene, value in pd.concat([series.nlargest(5),series.nsmallest(5)]).items():
                top.append(dict(source=source,signature=kind,name=name,gene=gene,adjusted_contribution=value))
    keys = CELL+["gene"]
    counts = parts.assign(down=parts.direction.lt(0), up=parts.direction.gt(0))
    drug_counts = counts.groupby(keys+["name"])[["down","up"]].sum()
    null_counts = counts[counts.name.isin(CONTROLS)].groupby(keys)[["down","up"]].sum().add_prefix("untreated_")
    result = pd.DataFrame(top).join(drug_counts,on=keys+["name"]).join(null_counts,on=keys)
    for col in ["down","up","untreated_down","untreated_up"]:
        result[col] = result[col].fillna(0).astype(int)
    result["measured_change"] = [signatures[r.signature].loc[r.gene] for r in result.itertuples()]
    return result


def historical(sigs):
    common_names = {"losartan","telmisartan","omeprazole","zoledronic acid"}
    locations = {"day9": (RESULTS/"generations").glob("seed*.json"),
                 "oc_like": (RESULTS/"losartan_check").glob("seed_*.json")}
    records = []
    for source, paths in locations.items():
        for path in sorted(paths):
            for r in json.loads(path.read_text())["rows"]:
                if r["name"] in common_names:
                    signed = signed_genes(r["text"],r["hit_cap"])
                    for kind in OBSERVED:
                        value = project(signed,sigs[kind])
                        records.append(dict(source=source,signature=kind,name=r["name"],seed=r["seed"],
                                            score=value.sum(),matched=len(value)))
    table = pd.DataFrame(records)
    assert len(table) == 4*(2+4)*2
    return table


def main():
    torch.set_num_threads(1)
    sigs = contrasts()
    sig_table = pd.DataFrame(sigs)
    sig_table.to_csv(OUT / "signatures.csv", index_label="gene")
    historical(sigs).to_csv(OUT / "archived_cross_scores.csv", index=False)
    raw, parts = read_scores(sigs)
    frame, untreated, summary = compare(raw)
    ranking, stability, decision = decide(frame,summary)
    frame.to_csv(OUT / "draw_scores.csv",index=False)
    untreated.to_csv(OUT / "untreated.csv")
    summary.to_csv(OUT / "by_context.csv",index=False)
    ranking.to_csv(OUT / "ranking.csv",index=False)
    stability.to_csv(OUT / "repeatability.csv",index=False)
    primary = summary[summary.signature.isin(OBSERVED) & summary.length.eq("full")]
    matrix = primary.pivot(index="name",columns=CELL,values="rank")
    swaps = []
    for a,b in combinations(matrix.columns,2):
        swaps.append(dict(source_a=a[0],signature_a=a[1],source_b=b[0],signature_b=b[1],
                          rank_spearman=matrix[a].corr(matrix[b],method="spearman"),
                          mean_absolute_rank_change=(matrix[a]-matrix[b]).abs().mean()))
    pd.DataFrame(swaps).to_csv(OUT/"context_comparisons.csv",index=False)
    gene_drivers(parts,summary,sigs).to_csv(OUT / "gene_contributions.csv",index=False)
    (OUT/"decision.json").write_text(json.dumps(decision,indent=2,allow_nan=False)+"\n")
    print(ranking.to_string(index=False))
    print(stability.to_string(index=False))
    print(decision)


if __name__ == "__main__":
    main()
