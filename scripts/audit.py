"""Replay model artifacts and check that reported scores trace to original samples."""
import json

import numpy as np
import pandas as pd
import torch
from scipy.special import expit
from sklearn.metrics import roc_auc_score

from cohorts import RESULTS, SEEDS, bmd_cohort, osteoclast
from fetch import fetch
from generator import OUT, build, energy
from score import signed_genes


def check_screen():
    scores = pd.read_csv(RESULTS / "drug_draws.csv")
    ranking = pd.read_csv(RESULTS / "drug_ranking.csv", index_col="name")
    decision = json.loads((RESULTS / "screen_decision.json").read_text())
    wide = scores.pivot(index="name", columns="seed", values="score")
    np.testing.assert_allclose(wide.mean(axis=1), ranking.loc[wide.index, "mean_score"])
    rho = wide[11].corr(wide[29], method="spearman")
    np.testing.assert_allclose(rho, decision["rank_spearman"])
    assert decision["minimum_matched_genes"] == int(scores.matched.min())
    good = int((ranking.query("role == 'established'")["rank"] <= len(wide) / 2).sum())
    assert decision["controls_in_top_half"] == good
    assert decision["advance_to_blinded_retest"] == (rho >= .5 and good >= 2 and scores.matched.min() >= 10)
    assert signed_genes("+ACP5 -ACP5 -CTSK +PART", True).to_dict() == {"ACP5": 1, "CTSK": -1}


def main():
    fetch(verify_only=True)
    dev, meta = bmd_cohort("GSE56815")
    ext, external_meta = bmd_cohort("GSE7158")
    y = pd.read_csv(RESULTS / "bmd_predictions.csv", index_col="sample")
    assert set(y.query("cohort == 'development_oof'").index) == set(meta.index)
    scores = y.loc[external_meta.index]
    universe = np.load(RESULTS / "models/bmd_rank_universe.npz")["probes"]
    ranked = ext.loc[universe].rank(pct=True).T
    for name in ["logistic", *[f"mlp_{s}" for s in SEEDS]]:
        fit = np.load(RESULTS / f"models/bmd_{name}.npz")
        x = (ranked[fit["features"]].to_numpy() - fit["scaler_mean"]) / fit["scaler_sd"]
        if name.startswith("mlp"):
            hidden = np.tanh(x @ fit["w0"] + fit["b0"])
            p = expit(hidden @ fit["w1"] + fit["b1"])
        else:
            p = expit(x @ fit["w"] + fit["bias"])
        np.testing.assert_allclose(scores[name], p.ravel(), rtol=1e-10, atol=1e-12)
    training = json.loads((RESULTS / "training.json").read_text())
    np.testing.assert_allclose(roc_auc_score(external_meta.low, scores.mlp_ensemble),
                               training["bmd"]["external"]["neural"]["auc"])

    expr, m = osteoclast()
    profile_rows = pd.read_csv(RESULTS / "profile_folds.csv")
    for donor, train in m.groupby("donor"):
        rows = profile_rows[profile_rows.donor.eq(donor)]
        assert len(rows) == len(train) * len(SEEDS)
        assert set(rows["sample"]) == set(train.index)
        other = m.loc[m.donor.ne(donor)]
        panel = expr.loc[other.index].var().nlargest(512).index
        day_mean = expr.loc[other.index, panel].groupby(other.day).mean()
        ref = ((day_mean.loc[train.day].to_numpy() - expr.loc[train.index, panel].to_numpy()) ** 2).mean(1)
        np.testing.assert_allclose(rows[rows.seed.eq(SEEDS[0])].day_mean_mse, ref)

    torch.set_num_threads(1)
    rank = dev.loc[~dev.index.str.startswith("AFFX-")].rank(pct=True).T
    held = pd.read_csv(OUT / "held_out.csv")
    qc = []
    for group in ["high", "low"]:
        for seed in [11, 29]:
            fit = torch.load(OUT / f"{group}_{seed}.pt", map_location="cpu", weights_only=False)
            assert set(fit["train_ids"]).isdisjoint(fit["test_ids"])
            z = (rank[fit["panel"]]-np.array(fit["center"])) / np.array(fit["sd"])
            model = build(seed)
            model.load_state_dict(fit["trainer"])
            gen = model.sample(512, generator=torch.Generator().manual_seed(3000)).detach().numpy()
            rows = held[(held.bmd == group) & (held.seed == seed)].set_index("sample").loc[fit["test_ids"]]
            np.testing.assert_allclose(rows.generator, energy(z.loc[fit["test_ids"]], gen))
            np.testing.assert_allclose(rows.empirical, energy(z.loc[fit["test_ids"]], z.loc[fit["train_ids"]]))
            unscaled = gen*np.array(fit["sd"]) + np.array(fit["center"])
            qc.append(dict(bmd=group, seed=seed, coordinates_outside_rank_range=float(
                ((unscaled < 0) | (unscaled > 1)).mean())))
    (OUT / "range_check.json").write_text(json.dumps(qc, indent=2)+"\n")
    check_screen()
    print("Verified six GEO inputs, external classifier predictions, donor splits, empirical scores, four generator replays and drug decision.")


if __name__ == "__main__":
    main()
