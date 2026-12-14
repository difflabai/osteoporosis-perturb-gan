"""Forecast log fracture ratios with entirely unseen active molecules."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

from trials import HERE, PANELS, development, held, save

SEED = 1212
AXES = ["v17", "separate", "empirical", "direct"]


def chemistry():
    t = pd.read_csv(HERE / "model/panel.csv")
    get = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    fingerprints = []
    for r in t.itertuples():
        m = Chem.MolFromSmiles(r.smiles)
        if Chem.MolToInchiKey(m) != r.key:
            raise ValueError("Wrong compound")
        fingerprints.append(get.GetFingerprint(m))
    kernel = np.array(
        [DataStructs.BulkTanimotoSimilarity(u, fingerprints) for u in fingerprints]
    )
    return pd.DataFrame(kernel, columns=t.name, index=t.name)


def molecular():
    t = pd.read_csv(HERE / "model/scores.csv")
    layers = {}
    for k, d in t.groupby("check"):
        a = d.pivot(index="name", columns="rule", values="score")
        if (
            set(a.columns) != set(AXES)
            or a.shape != (12, 4)
            or not np.isfinite(a.to_numpy()).all()
        ):
            raise ValueError("Missing projection")
        layers[k] = a
    if set(layers) != {
        "full",
        "omit_61",
        "omit_127",
        "omit_293",
        "omit_day9",
        "omit_oc_like",
    }:
        raise ValueError("Incomplete controls")
    return layers


def weights(t):
    counts = t.drug.value_counts()
    return 1 / t.drug.map(counts).to_numpy(dtype=float)


def ridge(y, w, x, z, k=None, test=None):
    """Kernel ridge with unpenalized x terms and one unit of weight per drug."""
    if np.linalg.matrix_rank(x) != x.shape[1]:
        raise ValueError("Need variation in the training hip measurements")
    if k is None:
        return z @ np.linalg.solve((x.T * w) @ x, (x.T * w) @ y)
    dim = x.shape[1]
    lhs = np.block([[k + np.diag(2 / w), x], [x.T, np.zeros((dim, dim))]])
    sol = np.linalg.solve(lhs, np.r_[y, np.zeros(dim)])
    return np.column_stack([test, z]) @ sol


def predict(train, test, kernel=None, features=None):
    if set(train.drug) & set(test.drug):
        raise ValueError("The same drug occurs in training and test")
    w = weights(train)
    y = np.log(train.ratio.to_numpy())
    avg = np.average(y, weights=w)
    n = len(test)
    out = {"no_effect": np.zeros(n), "training_mean": np.full(n, avg)}
    g = train.group.to_numpy()
    same = g[None, :] == test.group.to_numpy()[:, None]
    votes = same * w
    out["class"] = (votes @ y + 2 * avg) / (votes.sum(1) + 2)
    x = np.column_stack((np.ones(len(train)), train.bmd))
    z = np.column_stack((np.ones(n), test.bmd))
    out["hip_change"] = ridge(y, w, x, z)
    out["hip_class"] = ridge(
        y, w, x, z, (g[:, None] == g[None, :]).astype(float), same.astype(float)
    )

    def add(label, K, U):
        out[label] = ridge(y, w, x[:, :1], z[:, :1], K, U)
        out["hip_" + label] = ridge(y, w, x, z, K, U)

    if kernel is not None:
        add(
            "chemistry",
            kernel.loc[train.drug, train.drug].values,
            kernel.loc[test.drug, train.drug].values,
        )
    if features is not None:
        for label in AXES:
            a = features.loc[train.drug, label].values
            b = features.loc[test.drug, label].values
            mu = np.average(a, weights=w)
            scale = np.sqrt(np.average((a - mu) ** 2, weights=w))
            if scale < 1e-12:
                raise ValueError("No variation on " + label)
            v = (a - mu) / scale
            add(label, np.outer(v, v), np.outer((b - mu) / scale, v))
    return pd.DataFrame(out, index=test.index)


def subsets(frame):
    yield "primary", frame
    yield "class_out", frame
    for q in [0.5, 0.75]:
        yield f"curve_{q}", frame
    for j in [-1, 1]:
        yield (
            "pixel_lower" if j < 0 else "pixel_upper",
            frame.assign(ratio=frame.ratio + j * frame.err),
        )
    single = frame.groupby(["drug", "group"], as_index=False).agg(
        bmd=("bmd", "mean"), ratio=("ratio", lambda r: np.exp(np.log(r).mean()))
    )
    yield "per_drug", single.assign(trial=single.drug)
    only = frame[frame.table]
    if only.drug.nunique() >= 3:
        yield "printed_only", only


def indices(frame, design):
    hold = "group" if design == "class_out" else "drug"
    for label, group in frame.groupby(hold):
        train = frame[frame[hold] != label]
        if design.startswith("curve_"):
            # Fixed, nested sampling without a test drug. Same order across methods.
            seed = int(hashlib.sha256(f"{SEED}-{label}".encode()).hexdigest()[:8], 16)
            order = np.random.default_rng(seed).permutation(sorted(train.drug.unique()))
            size = max(2, round(len(order) * float(design.split("_")[1])))
            train = train[train.drug.isin(order[:size])]
        yield train, group


def validate(frame, design, kernel=None, features=None):
    out = []
    for u, v in indices(frame, design):
        y = predict(u, v, kernel, features)
        out.append(y.assign(train_drugs=u.drug.nunique()))
    wide = pd.concat(out).loc[frame.index]
    if not wide.index.equals(frame.index) or wide.isna().any().any():
        raise ValueError("Incomplete held predictions")
    return wide


def metrics(frame, wide):
    err = wide.drop(columns=["train_drugs"])
    v = err.values
    y = np.log(frame.ratio.values)
    w = weights(frame)
    w = w / w.sum()
    z = v - y[:, None]
    i, j = np.triu_indices(len(y), 1)
    drug = frame.drug.to_numpy()
    ok = (drug[i] != drug[j]) & (np.abs(y[i] - y[j]) > 1e-12)
    i, j = i[ok], j[ok]
    corr = np.sign(y[i] - y[j])[:, None] * np.sign(np.round(v[i] - v[j], 12))
    rank = np.average((1 + corr) * 0.5, axis=0, weights=w[i] * w[j])
    return pd.DataFrame(
        {
            "model": err.columns,
            "comparisons": len(frame),
            "drugs": len(set(drug)),
            "median_train": wide.train_drugs.median(),
            "mae": w @ np.abs(z),
            "rmse": np.sqrt(w @ (z * z)),
            "bias": w @ z,
            "concordance": rank,
            "worst_trial": frame.trial.to_numpy()[np.abs(z).argmax(axis=0)],
            "worst_absolute": np.max(abs(z), axis=0),
        }
    )


def paired(frame, wide, primary):
    row = np.log(frame.ratio.to_numpy())
    loss = (
        (wide.drop(columns=["train_drugs"]).sub(row, axis=0))
        .abs()
        .groupby(frame.drug)
        .mean()
    )
    draws = np.random.default_rng(SEED).multinomial(
        len(loss), np.full(len(loss), 1 / len(loss)), 10000
    )
    out = []
    for k in loss.columns:
        if k == primary:
            continue
        delta = loss[primary] - loss[k]
        z = draws @ delta.to_numpy() / len(loss)
        out.append(
            {
                "primary": primary,
                "comparator": k,
                "drugs": len(loss),
                "difference": delta.mean(),
                "lo": np.quantile(z, 0.025),
                "hi": np.quantile(z, 0.975),
            }
        )
    return pd.DataFrame(out)


def external(dev, inputs, kernel=None, features=None):
    # Exactly the same molecule is excluded even if the trial or route differs.
    forecasts = []
    for _, test in inputs.groupby("drug"):
        train = dev[~dev.drug.isin(test.drug)]
        pred = predict(train, test, kernel, features)
        estimates = np.exp(pred)
        forecasts.append(
            estimates.assign(
                train_drugs=train.drug.nunique(),
                extrapolated=~test.bmd.between(train.bmd.min(), train.bmd.max()),
            )
        )
    return pd.concat(
        [
            inputs[["trial", "sample", "drug", "bmd", "comparison"]],
            pd.concat(forecasts).loc[inputs.index],
        ],
        axis=1,
    )


def run(folder, mode, write):
    data, _ = development(folder)
    others = held(folder)
    kernel = chemistry() if mode != "clinical" else None
    layers = molecular() if mode == "model" else {"full": None}
    if kernel is not None:
        data = data[data.drug.isin(kernel.index)]
        others = others[others.drug.isin(kernel.index)]
    stats = []
    boot = []
    new = []
    for endpoint in PANELS:
        frame = data[data.endpoint == endpoint].copy()
        pending = (
            others
            if endpoint in ["vertebral", "all"]
            else others[others["sample"] == "other"]
        )
        for layer, features in layers.items():
            for design, t in subsets(frame):
                if layer != "full" and design != "primary":
                    continue
                w = validate(t, design, kernel, features)
                stats.append(
                    metrics(t, w).assign(endpoint=endpoint, design=design, layer=layer)
                )
                if design == "primary" and layer == "full":
                    main = "hip_v17" if features is not None else "hip_change"
                    boot.append(paired(t, w, main).assign(endpoint=endpoint))
            new.append(
                external(frame, pending, kernel, features).assign(
                    endpoint=endpoint, layer=layer
                )
            )
    for name, dfs in [("evaluation", stats), ("paired", boot), ("forecast", new)]:
        save(mode + "_" + name, pd.concat(dfs, ignore_index=True), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("mode", choices=["clinical", "chemistry", "model"])
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.folder, args.mode, args.write)
