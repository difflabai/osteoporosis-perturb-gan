"""Hold out chemical families. Estimate all new-study inputs without listed labels."""

import argparse
import sys

import numpy as np
import pandas as pd

from common import HERE, MODS, ROOT, rankable, read, save
from response import axes, opposition

sys.path[:0] = [str(ROOT / "image_counts"), str(ROOT / "growth_transfer")]
from representations import fill, matrix, other_cells, prism, standardize


def model_set():
    q = rankable()
    d = read(HERE / "development.csv")
    if set(d.key) != set(q[q.fold.ge(0)].key) or set(d.role) != {"development"}:
        raise ValueError("Wrong training outcomes")
    fitted = q.merge(d[["key", "direct", "hit"]], how="left", validate="1:1").rename(
        columns={"direct": "target"}
    )
    fitted = fitted[fitted.fold.lt(0) | fitted.target.notna()].reset_index(drop=True)
    if not fitted.fold.lt(0).equals(
        fitted.target.isna()
    ) or not fitted.hit.isna().equals(fitted.target.isna()):
        raise ValueError("Target contamination")
    return fitted


def mean(values):
    count = np.isfinite(values).sum(axis=1)
    return np.where(count > 0, np.nansum(values, axis=1) / np.maximum(count, 1), np.nan)


def other(profiles, rna):
    a = axes()
    if not a.index.equals(pd.Index(read(ROOT / "mechanisms/direction.csv").gene)):
        raise ValueError("Gene order")
    # All three archives use their own saved gene vectors. Confirm common ordering for RNA inputs.
    import os
    from pathlib import Path

    for env in ["LUNG", "NEURON"]:
        z = read(
            Path(os.environ[env]) / "research/treatment/repurpose/contrasts.csv.gz"
        )
        if not pd.Index(z.gene).equals(a.index):
            raise ValueError("Different landmark genes")
    out = []
    for axis in [a.direct, a.separate]:
        out.append(np.column_stack([opposition(y, axis)[0] for y in profiles]))
    return np.column_stack([out[0], mean(out[0]), mean(out[1]), mean(rna[:, :2])])


def fit(views, extra, rna, profiles, inputs, x, tr, te):
    from model import kernels

    if set(x.family[tr]) & set(x.family[te]) or x.target[tr].isna().any():
        raise ValueError("Crossed families")
    y = x.target[tr].to_numpy()

    def ridge(k):
        a = k[np.ix_(tr, tr)] + np.eye(len(tr))
        return y.mean() + k[np.ix_(te, tr)] @ np.linalg.solve(a, y - y.mean())

    def block(raw):
        h = standardize(np.column_stack([raw, ~np.isfinite(raw)]), tr)
        return h @ h.T / raw.shape[1]

    pr = block(extra)
    rmat = np.mean([matrix(q, tr) for q in profiles] + [block(rna)], axis=0)
    fp, chem, assay, drug, measured, generated, _ = kernels(views, tr)
    knn = tr[np.argsort(-fp[np.ix_(te, tr)], axis=1, kind="stable")[:, :3]]
    combined = [pr, rmat, fp, chem, assay, drug, measured]
    z = fill(inputs, tr)[te]
    scores = np.column_stack(
        [
            z[:, :4],
            ridge(rmat),
            z[:, 4],
            ridge(pr),
            x.target.to_numpy()[knn].mean(axis=1),
            *[
                ridge(k)
                for k in (
                    fp,
                    chem,
                    assay,
                    drug,
                    measured,
                    np.mean(combined, axis=0),
                    generated,
                    np.mean([*combined, generated], axis=0),
                )
            ],
        ]
    )
    if not np.isfinite(scores).all():
        raise ValueError("Nonfinite input")
    return scores


def main(check):
    from model import vector_data

    x = model_set()
    keys = pd.Index(x.key)
    views = vector_data(keys)
    _, extra, known = prism(keys)
    profiles, rna = other_cells(keys)
    inputs = other(profiles, rna)
    x["prior"] = known
    x["rna_lines"] = np.isfinite(inputs[:, :2]).sum(axis=1)
    if not x.key.is_monotonic_increasing:
        raise ValueError("Tie order")
    rows = []
    for size in (25, 50, 75, 100):
        y = np.full((len(x), len(MODS)), np.nan)
        for fold in (-1, 0, 1, 2, 3, 4):
            eligible = x[(x.fold >= 0) & (x.fold != fold)]
            families = np.sort(eligible.order.unique())
            train = families[: int(np.ceil(len(families) * size / 100))]
            tr = eligible.index[eligible.order.isin(train)].to_numpy()
            te = x.index[x.fold.eq(fold)].to_numpy()
            y[te] = fit(views, extra, rna, profiles, inputs, x, tr, te)
            rows.append(
                {
                    "size": size,
                    "fold": fold,
                    "training_drugs": len(tr),
                    "training_families": len(train),
                    "evaluation": len(te),
                }
            )
        if not np.isfinite(y).all():
            raise ValueError("Missing score")
        save(f"inputs_{size}.csv.gz", x.join(pd.DataFrame(y, columns=MODS)), check)
        print(size, len(x), flush=True)
    save("folds.csv", pd.DataFrame(rows), check)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check", action="store_true")
    main(p.parse_args().check)
