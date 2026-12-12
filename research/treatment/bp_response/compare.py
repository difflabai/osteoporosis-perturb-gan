"""Compare fixed and locally fitted signatures among bisphosphonate-treated participants."""

import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from counts import QUALITY
from headers import HERE, files, save
from pairwise import allocations, curve, fixed, holm, loo

PRIMARY = ["measured_pair", "cellgemma_pair", "v17"]
SETS = ["primary", "enriched", "unfiltered", "common_qc", "downsample"]


def load(folder):
    x = files(folder)
    with np.load(folder / "local" / "sums.npz", allow_pickle=False) as raw:
        assert (
            raw["index_sha256"].item()
            == hashlib.sha256((folder / "index.csv").read_bytes()).hexdigest()
        )
        qc = raw["quality"]
        gene = raw["genes"]
        assert len(np.unique(gene)) == len(gene) == 19316
        sets = {}
        for k in SETS:
            table = raw[k].astype(float)
            sets[k] = pd.DataFrame(
                np.log1p(1.0e6 * table / table.sum(axis=1, keepdims=True)), columns=gene
            )
    ref = (x.group == "Normal").values
    y = (x.loc[~ref, "group"] == "BP-Success").astype(int).to_numpy()
    assert (len(y), int(y.sum()), ref.sum()) == (12, 5, 5)
    return sets, ref, y, qc[~ref]


def unit(a):
    n = np.linalg.norm(a, axis=-1, keepdims=True)
    assert np.isfinite(a).all() and (n > 0).all()
    return a / n


def references(genes, where, platform):
    root = HERE.parent
    sys.path[:0] = [str(root / "bisphosphonate"), str(root / "current_v17")]
    from evaluate import BIS, arrays, response
    from v17 import configuration

    configuration()
    actual = arrays(
        where / "GSE63009_series_matrix.txt.gz", platform / "GPL570.annot.gz"
    )
    a = pd.DataFrame(
        {k: response(actual, j) for j, k in enumerate(BIS[:2])}, index=actual.index
    )
    b = pd.read_csv(root / "bisphosphonate/predicted.csv.gz", index_col="gene")
    assert list(b)[:5] == list(BIS) and len(b.columns) == 14
    ix = genes.intersection(a.index).intersection(b.index)
    assert len(ix) > 8000
    out = {}
    for label, source in [("measured", a), ("cellgemma", b)]:
        rows = pd.DataFrame(
            unit(source.loc[ix].values.T).T, index=ix, columns=source.columns
        )
        out[label + "_pair"] = rows[list(BIS[:2])].mean(axis=1)
        for k in source:
            out[label + "_" + k] = rows[k]
        if label == "cellgemma":
            out[label + "_class"] = rows[list(BIS)].mean(axis=1)
    dr = root / "current_v17"
    original = pd.read_csv(dr / "directions.csv", index_col="gene")
    other = pd.read_csv(dr / "independent_directions.csv", index_col="gene")
    for key, values, pattern, size in [
        ("v17", original, "-(22|251)$", 6),
        ("empirical", original, "-empirical$", 3),
        ("separate", other, "-(22|251)$", 6),
    ]:
        cols = values.filter(regex=pattern)
        assert cols.shape[1] == size
        ix = genes.intersection(cols.index)
        out[key] = -cols.loc[ix].mean(axis=1)
    return out


def donor_scores(table, reference, refs):
    data = table.to_numpy()
    order = table.columns
    scores = {}
    removed = {}
    for k, v in refs.items():
        ix = order.get_indexer(v.index)
        assert (ix >= 0).all()
        vec = unit(v.values)
        groups = data[reference][:, ix]
        treated = data[~reference][:, ix]

        def project(baseline, treated=treated, vec=vec):
            return unit(treated - baseline.mean(axis=0)) @ vec

        scores[k] = project(groups)
        removed[k] = np.array(
            [project(np.delete(groups, i, axis=0)) for i in range(len(groups))]
        )
    return scores, removed


def estimate(y, scores, ref_omit, refs, label):
    perm = allocations(len(y), int(y.sum()))
    idx = np.flatnonzero((perm == y).all(axis=1)).item()
    items = []
    for name, score in scores.items():
        all_auc = fixed(score, perm)
        auc = all_auc[idx]
        leave = np.array(
            [
                fixed(np.delete(score, i), np.delete(y, i)[None, :])[0]
                for i in range(len(y))
            ]
        )
        alt = np.array([fixed(s, y[None, :])[0] for s in ref_omit[name]])
        items.append(
            {
                "profile": label,
                "reference": name,
                "genes": len(refs[name]),
                "success_mean": score[y == 1].mean(),
                "failure_mean": score[y == 0].mean(),
                "auc": auc,
                "p": np.mean(all_auc >= auc - 1e-12),
                "treated_min": leave.min(),
                "treated_max": leave.max(),
                "control_min": alt.min(),
                "control_max": alt.max(),
            }
        )
    return pd.DataFrame(items)


def classifiers(designs, y):
    perm = allocations(len(y), int(y.sum()))
    idx = np.flatnonzero((perm == y).all(axis=1)).item()
    rows = []
    for name, table in designs.items():
        all_pred = loo(table, perm)
        observed = all_pred[idx]
        np.testing.assert_allclose(
            curve(table, y, 1, repeats=1)[0], observed, atol=1.0e-10
        )
        for frac in (0.5, 0.75, 1.0):
            values = curve(table, y, frac) if frac < 1 else np.array([observed])
            rows.append(
                {
                    "input": name,
                    "fraction": frac,
                    "pairs": int(y.sum() * (1 - y).sum()),
                    "auc": values.mean(),
                    "min_subsample": values.min(),
                    "max_subsample": values.max(),
                    "n": len(values),
                    "p": np.mean(all_pred >= observed - 1.0e-12)
                    if frac == 1
                    else np.nan,
                }
            )
    return pd.DataFrame(rows)


def technical(z, y):
    rows = []
    for k, v in zip(QUALITY, z.T, strict=True):
        value = fixed(v, y[None, :]).item()
        rows.append(
            {
                "measure": k,
                "auc_higher": value,
                "stronger_direction": max(value, 1 - value),
                "success_mean": v[y == 1].mean(),
                "failure_mean": v[y == 0].mean(),
            }
        )
    return pd.DataFrame(rows)


def gates(scores, model):
    data = (
        scores[scores.profile == "primary"].set_index("reference").loc[PRIMARY].copy()
    )
    data["adjusted"] = holm(data.p.values)
    for k in SETS[1:]:
        data["auc_" + k] = scores[scores.profile == k].set_index("reference").auc
    other = model[(model.input == "technical") & (model.fraction == 1.0)].auc.item()
    data["above_technical"] = data.auc > other
    data["direction_stable"] = (data.auc_enriched > 0.5) & (data.auc_unfiltered > 0.5)
    data["qualifies"] = (
        (data.auc >= 0.8)
        & (data.adjusted < 0.05)
        & (data.treated_min > 0.7)
        & (data.control_min > 0.7)
        & data.direction_stable
        & data.above_technical
    )
    return data.reset_index()


def main(where, platform, write):
    sets, ref, y, qc = load(where)
    refs = references(sets["primary"].columns, where.parent, platform)
    scores = []
    for name, table in sets.items():
        s, r = donor_scores(table, ref, refs)
        scores.append(estimate(y, s, r, refs, name))
    all_scores = pd.concat(scores, ignore_index=True)
    tech = technical(qc, y)
    learner = classifiers({"technical": qc, "RNA": sets["primary"].values[~ref]}, y)
    choice = gates(all_scores, learner)
    for name, table in [
        ("transfer", all_scores),
        ("quality_scores", tech),
        ("classifiers", learner),
        ("decision", choice),
    ]:
        save(name, table, write)
    print(
        choice[
            [
                "reference",
                "genes",
                "auc",
                "adjusted",
                "treated_min",
                "control_min",
                "auc_enriched",
                "qualifies",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
    print(learner.round(4).to_string(index=False))
    print(tech.round(4).to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("where", type=Path)
    p.add_argument("platform", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    main(args.where, args.platform, args.write)
