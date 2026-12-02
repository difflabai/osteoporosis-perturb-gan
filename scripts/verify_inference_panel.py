"""Verify paired generation, untreated comparisons, network coverage and the decision using the saved outputs."""
import json

import numpy as np
import pandas as pd

from cohorts import RESULTS
from inference_panel import BATCH, CAP, CONTROLS, OUT, SEEDS, SOURCES, drugs, order, outputs, prompt_file, prompts, read_batch, settings
from score import signed_genes


def verify():
    names = [d["name"] for d in drugs()]
    generated = {}
    expected_prompts = prompts()
    for source in SOURCES:
        actual = json.loads(prompt_file(source).read_text())
        assert actual == expected_prompts[source] and actual[CONTROLS[0]] == actual[CONTROLS[1]]
        for seed in SEEDS:
            batches = []
            for batch in range(2):
                cfg = settings(source, seed, batch)
                rows = read_batch(outputs(source,seed,batch), cfg)
                batches.extend(rows)
                for r in rows:
                    assert r["hit_cap"] == (r["n_tokens"] == CAP)
                    assert r["text"].startswith(r["prefix_text"])
                    generated[source,seed,r["name"]] = r
            assert [r["name"] for r in batches] == order(seed)
    assert len(generated) == 256
    for name in [*names, *CONTROLS]:
        assert sorted(order(seed).index(name) % BATCH for seed in SEEDS) == list(range(BATCH))
    # Independent expression table archived before this protocol; align to its shared genes.
    signed_changes = pd.read_csv(RESULTS/"maturation_signature.csv",index_col="gene").dropna()
    raw = pd.read_csv(OUT/"draw_scores.csv")
    assert len(raw) == len(generated)*3*2 and not raw.duplicated(["source","signature","length","name","seed"]).any()
    assert np.isfinite(raw[["score","vs_untreated","matched"]].values).all()
    by_gene = pd.read_csv(OUT/"signatures.csv",index_col="gene")
    for kind,col in [("paired","maturation"),("independent","independent_delta")]:
        s = signed_changes[col]
        np.testing.assert_allclose(by_gene[kind].sort_index(),s.reindex(by_gene.index).sort_index(),atol=1e-12)
    expected = []
    for (source,seed,name), row in generated.items():
        genes = signed_genes(row["text"],row["hit_cap"])
        ix = genes.index.intersection(signed_changes.index)
        for kind,col in [("paired","maturation"),("independent","independent_delta")]:
            expected.append(dict(source=source,signature=kind,name=name,seed=seed,
                                 score=-(genes[ix]*signed_changes.loc[ix,col]).mean()))
    ix = ["source","signature","name","seed"]
    replay = pd.DataFrame(expected).set_index(ix).score.sort_index()
    summary = raw[raw.signature.ne("network") & raw.length.eq("full")].set_index(ix).sort_index()
    assert replay.index.equals(summary.index)
    np.testing.assert_allclose(replay,summary.score,atol=1e-12)
    ranked = []
    reliable = True
    for (source,kind), block in summary.reset_index().groupby(["source","signature"]):
        table = block.pivot(index="name",columns="seed",values="score")
        base = table.loc[list(CONTROLS)].mean(axis=0)
        difference = table.loc[names].subtract(base, axis=1)
        expected_delta = difference.stack().sort_index()
        got = block[block.name.isin(names)].set_index(["name","seed"]).vs_untreated.sort_index()
        np.testing.assert_allclose(got,expected_delta,atol=1e-12)
        reliable &= (difference[list(SEEDS[:4])].mean(axis=1).corr(difference[list(SEEDS[4:])].mean(axis=1),method="spearman") >= .5)
        ranked.append(pd.DataFrame(dict(rank=difference.mean(axis=1).rank(ascending=False),wins=(difference>0).sum(axis=1))))
    grid = pd.concat(ranked).groupby(level="name").agg(worst=("rank","max"),mean=("rank","mean"),min_wins=("wins","min"))
    grid = grid.reset_index().sort_values(["worst","mean","name"])
    ranking = pd.read_csv(OUT/"ranking.csv")
    assert ranking.name.tolist() == grid.name.tolist()
    np.testing.assert_allclose(ranking.minimum_wins,grid.min_wins)
    decision = json.loads((OUT/"decision.json").read_text())
    assert decision["repeatable_in_every_combination"] == bool(reliable)
    qualifies = grid.worst.le(3) & grid.min_wins.ge(6) & reliable & (summary.matched.min()>=10)
    assert decision["assay_shortlist"] == grid.loc[qualifies,"name"].tolist()[:2]
    print(f"Replayed {len(generated)} predictions, 512 primary projections and the two-slot decision.")


if __name__ == "__main__":
    verify()
