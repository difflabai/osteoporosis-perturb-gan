"""Measure supervised training duration and compare two neural architectures per task."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import warnings

import numpy as np
import pandas as pd
import torch
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from torch import nn

from cohorts import SEEDS, bmd_cohort, osteoclast
from long_generators import OUT
from train import day_inputs

PROFILE_STEPS = (100, 1000, 5000, 10000, 20000)


def train_day(donor):
    torch.set_num_threads(1)
    expr, meta = osteoclast()
    train = meta.loc[meta.donor.ne(donor)]
    test = meta.loc[meta.donor.eq(donor)]
    genes = expr.loc[train.index].var().nlargest(512).index
    target = expr.loc[train.index, genes]
    center = torch.tensor(target.mean().to_numpy(np.float32))
    y = torch.tensor(target.to_numpy(np.float32)) - center
    x = day_inputs(train.day)
    folder = OUT / "maturation" / f"donor_{donor}"
    folder.mkdir(parents=True, exist_ok=True)
    scores = []
    for arch in ("tanh", "linear"):
        for seed in SEEDS:
            torch.manual_seed(seed)
            model = (nn.Sequential(nn.Linear(4, 12), nn.Tanh(), nn.Linear(12, 512)) if arch == "tanh"
                     else nn.Linear(4, 512))
            optimizer = torch.optim.AdamW(model.parameters(), lr=.012, weight_decay=.01)
            previous = 0
            for step in PROFILE_STEPS:
                for _ in range(previous, step):
                    optimizer.zero_grad()
                    nn.functional.mse_loss(model(x), y).backward()
                    optimizer.step()
                previous = step
                with torch.no_grad():
                    train_loss = nn.functional.mse_loss(model(x), y).item()
                    pred = (model(day_inputs(test.day)) + center).numpy()
                err = ((expr.loc[test.index, genes].to_numpy() - pred)**2).mean(1)
                for sample, mse in zip(test.index, err):
                    scores.append(dict(donor=donor, sample=sample, family=arch, seed=seed, step=step,
                                       train_mse=train_loss, dev_mse=mse))
            path = folder / f"{arch}_{seed}.pt"
            torch.save(dict(state=model.state_dict(), genes=genes.tolist(), center=center,
                            training_ids=train.index.tolist(), optimizer_steps=previous), path.with_suffix(".tmp"))
            path.with_suffix(".tmp").replace(path)
    pd.DataFrame(scores).to_csv(folder / "scores.csv", index=False)
    print(f"Completed maturation donor {donor}", flush=True)


def classification():
    dev, md = bmd_cohort("GSE56815")
    ext, me = bmd_cohort("GSE7158")
    probes = np.load(OUT.parent / "models/bmd_rank_universe.npz")["probes"]
    x, z = dev.loc[probes].rank(pct=True).T, ext.loc[probes].rank(pct=True).T
    strata = md.low.astype(str) + md.state
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=83)
    root = OUT / "bmd_classification"
    root.mkdir(exist_ok=True, parents=True)
    fits, preds = [], []
    for fold, (a, b) in enumerate([*splitter.split(x, strata), (np.arange(len(x)), None)]):
        test = z if b is None else x.iloc[b]
        labels = me.low if b is None else md.low.iloc[b]
        selector = SelectKBest(f_classif, k=32).fit(x.iloc[a], md.low.iloc[a])
        raw = selector.transform(x.iloc[a])
        scaler = StandardScaler().fit(raw)
        features = scaler.transform(raw)
        hold = scaler.transform(selector.transform(test))
        for name, dims in [("tanh8", (8,)), ("tanh16x8", (16, 8))]:
            for seed in SEEDS:
                net = MLPClassifier(hidden_layer_sizes=dims, activation="tanh", solver="lbfgs",
                                    alpha=5., max_iter=10000, max_fun=150000, random_state=seed)
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter("always", ConvergenceWarning)
                    net.fit(features, md.low.iloc[a])
                failures = [str(w.message) for w in caught if issubclass(w.category, ConvergenceWarning)]
                fits.append(dict(fold=fold, name=name, seed=seed, iterations=net.n_iter_,
                                 objective=net.loss_, convergence_warning=" | ".join(failures)))
                for sample, label, prob in zip(test.index, labels, net.predict_proba(hold)[:, 1]):
                    preds.append(dict(sample=sample, cohort="external" if b is None else "development",
                                      fold=fold, family=name, seed=seed, low=int(label), probability=prob))
                if b is None:
                    weights = dict(features=probes[selector.get_support()], mean=scaler.mean_, sd=scaler.scale_)
                    for i, (w, bias) in enumerate(zip(net.coefs_, net.intercepts_)):
                        weights[f"w{i}"], weights[f"b{i}"] = w, bias
                    np.savez_compressed(root / f"{name}_{seed}.npz", **weights)
    df = pd.DataFrame(preds)
    df.to_csv(root / "predictions.csv", index=False)
    pd.DataFrame(fits).to_csv(root / "solver.csv", index=False)
    ensemble = df.groupby(["sample", "cohort", "family", "low"]).probability.mean().reset_index()
    rows = []
    for (family, cohort), subset in ensemble.groupby(["family", "cohort"]):
        rows.append(dict(family=family, cohort=cohort, auc=roc_auc_score(subset.low, subset.probability)))
    pd.DataFrame(rows).to_csv(root / "summary.csv", index=False)
    # The archived three-seed ensemble used the same shallow network with a 1,000-iteration ceiling.
    old = pd.read_csv(OUT.parent / "bmd_predictions.csv", index_col="sample")
    shallow = ensemble.query("family == 'tanh8'").set_index("sample").loc[old.index]
    print(f"Max shallow-ensemble difference from original: {abs(old.mlp_ensemble - shallow.probability).max():.3g}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    classification()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(train_day, range(1, 9)))
    slices = [pd.read_csv(OUT / "maturation" / f"donor_{i}" / "scores.csv") for i in range(1, 9)]
    scores = pd.concat(slices, ignore_index=True)
    grouped = scores.groupby(["family", "step", "donor"])[["train_mse", "dev_mse"]].mean()
    grouped.groupby(["family", "step"]).mean().to_csv(OUT / "maturation" / "summary.csv")


if __name__ == "__main__":
    main()
