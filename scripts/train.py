"""Fit donor-held-out neural models and compare frozen predictions with simple baselines."""
import json

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from torch import nn

from cohorts import RESULTS, SEEDS, bmd_cohort, external_osteoclast, osteoclast, paired_signature

MODELS = RESULTS / "models"
DAYS = [0, 2, 5, 9]


def day_inputs(day):
    return torch.tensor(np.array(day)[:, None] == DAYS, dtype=torch.float32)


def profile_benchmark():
    expr, meta = osteoclast()
    records = []
    for donor in [*sorted(meta.donor.unique()), None]:
        train = meta if donor is None else meta.loc[meta.donor.ne(donor)]
        genes = expr.loc[train.index].var().nlargest(512).index
        target = expr.loc[train.index, genes]
        center = target.mean().to_numpy(dtype=np.float32)
        y = torch.tensor(target.to_numpy(np.float32) - center)
        x = day_inputs(train.day)
        baseline = target.groupby(train.day).mean()
        for seed in SEEDS:
            torch.manual_seed(seed)
            model = nn.Sequential(nn.Linear(4, 12), nn.Tanh(), nn.Linear(12, len(genes)))
            optim = torch.optim.AdamW(model.parameters(), lr=0.012, weight_decay=0.01)
            for _ in range(100):
                optim.zero_grad()
                nn.functional.mse_loss(model(x), y).backward()
                optim.step()
            if donor is None:
                torch.save(dict(weights=model.state_dict(), center=torch.from_numpy(center),
                                genes=genes.tolist(), days=DAYS), MODELS / f"profile_{seed}.pt")
                continue
            test = meta.loc[meta.donor.eq(donor)]
            with torch.no_grad():
                pred = model(day_inputs(test.day)).numpy() + center
            truth = expr.loc[test.index, genes].to_numpy()
            for sample, day, a, b in zip(test.index, test.day, ((pred-truth)**2).mean(1),
                                         ((baseline.loc[test.day].to_numpy()-truth)**2).mean(1)):
                records.append(dict(sample=sample, donor=int(donor), day=day, seed=seed,
                                    network_mse=a, day_mean_mse=b))
    folds = pd.DataFrame(records)
    folds.to_csv(RESULTS / "profile_folds.csv", index=False)
    by_donor = folds.groupby("donor")[["network_mse", "day_mean_mse"]].mean()
    external, labels = external_osteoclast()
    signature, donors = paired_signature(expr, meta)
    if set(labels["cell type"]) != {"OC-like cells", "PBMC"}:
        raise ValueError("Unexpected external cell types")
    delta = external.loc[labels["cell type"].eq("OC-like cells")].mean() - external.loc[labels["cell type"].eq("PBMC")].mean()
    common = signature.index.intersection(delta.index)
    # Exclude undetected genes in discovery only. External readouts never define the signature.
    common = common[expr.loc[:, common].max().gt(0).values]
    top = signature.loc[common].abs().nlargest(512).index
    pd.DataFrame(dict(maturation=signature, independent_delta=delta.reindex(signature.index))).to_csv(
        RESULTS / "maturation_signature.csv", index_label="gene")
    return dict(n_profiles=len(meta), n_donors=meta.donor.nunique(), n_paired_donors=len(donors),
                network_mse=by_donor.network_mse.mean(), day_mean_mse=by_donor.day_mean_mse.mean(),
                network_wins=int((by_donor.network_mse < by_donor.day_mean_mse).sum()),
                external_profiles=len(labels), external_shared_genes=len(common),
                external_signature_spearman=float(spearmanr(signature[common], delta[common]).statistic),
                top512_sign_agreement=float((np.sign(signature[top]) == np.sign(delta[top])).mean()))


def auc_with_interval(y, score):
    y, score = np.asarray(y), np.asarray(score)
    low, high = np.where(y == 1)[0], np.where(y == 0)[0]
    rng = np.random.default_rng(380)
    draws = []
    for _ in range(2000):
        ix = np.r_[rng.choice(low, len(low)), rng.choice(high, len(high))]
        draws.append(roc_auc_score(y[ix], score[ix]))
    return dict(auc=roc_auc_score(y, score), interval=np.quantile(draws, [.025, .975]).tolist())


def bmd_benchmark():
    dev, train_meta = bmd_cohort("GSE56815")
    ext, ext_meta = bmd_cohort("GSE7158")
    # Match identical assayed probes on the related Affymetrix platforms, without external outcomes.
    probes = dev.index.intersection(ext.index).sort_values()
    probes = probes[~probes.str.startswith("AFFX-")]
    def prepare(frame):
        ranked = frame.loc[probes].rank(axis=0, pct=True)
        if ranked.isna().any().any():
            raise ValueError("Missing shared-probe intensity")
        return ranked.T
    x, z = prepare(dev), prepare(ext)
    strata = train_meta.low.astype(str) + train_meta.state
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=83)
    rows = []
    for fold, (a, b) in enumerate([*splitter.split(x, strata), (np.arange(len(x)), None)]):
        X = z if b is None else x.iloc[b]
        y = train_meta.low.iloc[a]
        scores = {}
        for name in ["logistic", *[f"mlp_{s}" for s in SEEDS]]:
            est = LogisticRegression(C=0.1, max_iter=1000) if name == "logistic" else MLPClassifier(
                hidden_layer_sizes=(8,), activation="tanh", solver="lbfgs", alpha=5.0,
                max_iter=1000, random_state=int(name.split("_")[1]))
            pipeline = make_pipeline(SelectKBest(f_classif, k=32), StandardScaler(), est)
            pipeline.fit(x.iloc[a], y)
            scores[name] = pipeline.predict_proba(X)[:, 1]
            if b is None:
                features, scale = pipeline.steps[0][1], pipeline.steps[1][1]
                weights = dict(features=probes[features.get_support()].to_numpy(dtype=str),
                               scaler_mean=scale.mean_, scaler_sd=scale.scale_)
                if name == "logistic":
                    weights.update(w=est.coef_.T, bias=est.intercept_)
                else:
                    for j, (w, bias) in enumerate(zip(est.coefs_, est.intercepts_)):
                        weights[f"w{j}"], weights[f"b{j}"] = w, bias
                np.savez_compressed(MODELS / f"bmd_{name}.npz", **weights)
        scores["mlp_ensemble"] = np.mean([scores[f"mlp_{seed}"] for seed in SEEDS], axis=0)
        fold_frame = pd.DataFrame(scores, index=X.index)
        fold_frame["cohort"] = "external" if b is None else "development_oof"
        fold_frame["fold"] = fold if b is not None else -1
        fold_frame["low_bmd"] = (ext_meta if b is None else train_meta).loc[X.index, "low"]
        rows.append(fold_frame)
    np.savez_compressed(MODELS / "bmd_rank_universe.npz", probes=probes.to_numpy(dtype=str))
    outcomes = pd.concat(rows)
    outcomes.to_csv(RESULTS / "bmd_predictions.csv", index_label="sample")
    summary = {}
    for cohort, group in outcomes.groupby("cohort"):
        summary[cohort] = dict(n=len(group), n_low=int(group.low_bmd.sum()),
                               neural=auc_with_interval(group.low_bmd, group.mlp_ensemble),
                               logistic=auc_with_interval(group.low_bmd, group.logistic))
    return summary


if __name__ == "__main__":
    torch.set_num_threads(2)
    MODELS.mkdir(exist_ok=True, parents=True)
    summary = dict(profile=profile_benchmark(), bmd=bmd_benchmark())
    report = json.dumps(summary, indent=2, default=lambda x: x.item(), allow_nan=False)
    (RESULTS / "training.json").write_text(report + "\n")
    print(report)
