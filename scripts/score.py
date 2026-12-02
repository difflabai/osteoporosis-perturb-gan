"""Apply the frozen scoring rule to complete CellGemma batches."""
import json
import re

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from cohorts import RESULTS, ROOT, file_hash, osteoclast, paired_signature


def signed_genes(text, truncated):
    # A stopped subword can be a different, valid gene symbol.
    if truncated and text and not text[-1].isspace():
        text = re.sub(r"\S+$", "", text)
    signs = {}
    for token in text.split():
        if re.fullmatch(r"[+-][A-Za-z0-9][A-Za-z0-9.-]*", token):
            signs.setdefault(token[1:].upper(), 1 if token[0] == "+" else -1)
    return pd.Series(signs, dtype=float)


def run():
    panel = ROOT / "protocols" / "drugs.csv"
    drugs = pd.read_csv(panel).set_index("name")
    expr, meta = osteoclast()
    sig, donors = paired_signature(expr, meta)
    rows = []
    settings = None
    for path in sorted((RESULTS / "generations").glob("*.json")):
        batch = json.loads(path.read_text())
        cfg = batch["settings"]
        if cfg["panel_sha256"] != file_hash(panel) or cfg["prompts_sha256"] != file_hash(RESULTS / "prompts.json"):
            raise ValueError("Generated data do not match the saved panel and prompts")
        if settings is not None and settings != cfg:
            raise ValueError("Inconsistent generation settings")
        settings = cfg
        for row in batch["rows"]:
            signed = signed_genes(row["text"], row["hit_cap"])
            common = signed.index.intersection(sig.index)
            score = float((-signed[common] * sig[common]).mean()) if len(common) else np.nan
            rows.append(dict(name=row["name"], seed=row["seed"], signed_genes=len(signed), matched=len(common),
                             up=int(signed[common].gt(0).sum()), down=int(signed[common].lt(0).sum()),
                             hit_cap=row["hit_cap"], score=score))
    detail = pd.DataFrame(rows).set_index(["name","seed"]).sort_index()
    required = pd.MultiIndex.from_product([drugs.index, [11, 29]], names=["name","seed"])
    if not detail.index.equals(required.sort_values()):
        raise ValueError("Screen must contain exactly one result for every protocol drug and seed")
    scores = detail.score.unstack()
    ranks = scores.rank(ascending=False, method="average")
    summary = drugs[["role", "cid"]].join(scores.add_prefix("score_seed_")).join(ranks.add_prefix("rank_seed_"))
    summary["mean_score"] = scores.mean(axis=1, skipna=False)
    summary["mean_rank"] = ranks.mean(axis=1, skipna=False)
    summary["rank"] = summary.mean_score.rank(ascending=False, method="average")
    summary = summary.sort_values(["rank", "mean_rank"])
    rho = float(spearmanr(scores[11], scores[29]).statistic)
    positive = int((summary.query("role == 'established'")["rank"] <= len(drugs)/2).sum())
    weakest = int(detail.matched.min())
    gates = dict(repeatability=bool(rho >= 0.5), control_recovery=positive >= 2, coverage=weakest >= 10)
    decision = dict(n_drugs=len(drugs), n_draws=len(detail), paired_signature_donors=donors,
                    rank_spearman=rho if np.isfinite(rho) else None, controls_in_top_half=positive,
                    minimum_matched_genes=weakest, outputs_hitting_cap=int(detail.hit_cap.sum()),
                    gates=gates, advance_to_blinded_retest=all(gates.values()))
    detail.to_csv(RESULTS / "drug_draws.csv")
    summary.to_csv(RESULTS / "drug_ranking.csv")
    (RESULTS / "screen_decision.json").write_text(json.dumps(decision, indent=2, allow_nan=False) + "\n")
    print(json.dumps(decision, indent=2))
    print(summary[["role", "rank", "mean_score"]])


if __name__ == "__main__":
    run()
