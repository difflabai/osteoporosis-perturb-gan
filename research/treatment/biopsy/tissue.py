"""Compare frozen single-compound forecasts with older participants' biopsy samples."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from datasets_geo import EST, series, verify
from measure import draw_indices
from reference import HERE, PRIMARY, save

CELLS = ["THP1", "NPC", "A549"]
MAIN = "Linked with ParticleGAN"
OBS = "Linked with measured state"
MODEL = "THP1|" + MAIN
CONTEXT = "THP1|" + OBS
BLIND = [
    "Training mean",
    "Three neighbors",
    "Fingerprint",
    "Character counts",
    "ChemBERTa",
    "Assay networks",
    "CellGemma prefix",
    "Combined chemistry",
    "Linked with prefix",
]
VIEWS = ["full", "fit_mean", "response_mean"]


def read():
    vectors = pd.read_csv(
        HERE / "vectors.csv.gz",
        index_col="gene",
        keep_default_na=False,
        float_precision="round_trip",
    )
    predicted = pd.read_csv(
        HERE / "transfer.csv.gz",
        index_col="gene",
        keep_default_na=False,
        float_precision="round_trip",
    )
    fits = pd.read_csv(HERE / "transfer_fits.csv", keep_default_na=False)
    if not (
        len(fits) == 38
        and len(predicted) == 978
        and set(fits.cell) == set(CELLS)
        and not fits.duplicated(["cell", "method"]).any()
        and vectors.index.is_unique
        and predicted.index.is_unique
    ):
        raise ValueError("Incomplete predictions")
    for c in CELLS:
        m = set(fits.loc[fits.cell.eq(c), "method"])
        want = set(BLIND + [MAIN, OBS, "CellGemma with ParticleGAN"])
        if c != "THP1":
            want.add("Observed")
        if m != want:
            raise ValueError("Check head coverage")
    return vectors, predicted, fits


def panel(vectors, predicted, fits, shared, view):
    if view not in VIEWS:
        raise ValueError("Unexpected offset")
    values = {}
    for row in fits.itertuples():
        k = row.cell + "|" + row.method
        value = predicted.loc[shared, k + "|full"]
        if view == "response_mean":
            value = value - predicted.loc[shared, row.cell + "|response_mean"]
        elif view == "fit_mean":
            value = value - predicted.loc[shared, k + "|fit_mean"]
        values[k] = value
    values["inverse|measured"] = -vectors.loc[shared, "direct"]
    values["inverse|ParticleGAN"] = -vectors.loc[shared, PRIMARY]
    return pd.DataFrame(values)


def unit(x):
    v = x - x.mean(axis=-1, keepdims=True)
    d = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.divide(v, d, out=np.full_like(v, np.nan, dtype=float), where=d > 1e-12)


def difference(x, y, draws):
    c, a = draws
    if not (len(y) == len(x) and (y[c] == 0).all() and (y[a] == 1).all()):
        raise ValueError("Wrong exposure")
    point = x[y == 1].mean(0) - x[y == 0].mean(0)
    resampled = np.zeros((len(c), x.shape[1]))
    for i in range(0, len(c), 64):
        s = slice(i, i + 64)
        resampled[s] = x[a[s]].mean(1) - x[c[s]].mean(1)
    if not np.isfinite(unit(np.vstack([point, resampled]))).all():
        raise ValueError("Constant measured response")
    return np.vstack([point, resampled])


def metrics(x, y, draws, contrast, model):
    p = unit(model[None, :])[0]
    if not np.isfinite(p).all():
        return np.full((len(contrast), 3), np.nan)
    cos = unit(contrast) @ p
    valid = (model != 0) & (contrast != 0)
    agree = ((np.sign(model) == np.sign(contrast)) & valid).sum(1) / valid.sum(1)
    score = x @ p
    c, a = draws
    placebo = np.vstack([score[y == 0], score[c]])
    treated = np.vstack([score[y == 1], score[a]])
    d = treated[:, :, None] - placebo[:, None, :]
    rate = ((d > 0) + 0.5 * (d == 0)).mean((1, 2))
    return np.column_stack([cos, agree, rate])


def bounds(x):
    if not np.isfinite(x).all():
        if np.isnan(x).all():
            return (np.nan,) * 3
        raise ValueError("Partial result")
    return (x[0], *np.quantile(x[1:], [0.025, 0.975]))


def compare(res):
    contrasts = []
    for baseline in ["THP1|" + k for k in BLIND] + [
        "A549|Observed",
        "NPC|Observed",
        "inverse|measured",
        "inverse|ParticleGAN",
        CONTEXT,
    ]:
        z = res[MODEL] - res[baseline]
        g, lo, hi = bounds(z)
        required = 0 if baseline == CONTEXT else 0.05
        applicable = np.isfinite(res[baseline]).all()
        contrasts.append(
            {
                "baseline": baseline,
                "gain": g,
                "low": lo,
                "high": hi,
                "required": required,
                "applicable": applicable,
                "passed": bool(applicable and g >= required and lo > 0),
            }
        )
    z = pd.DataFrame(contrasts)
    # Only the zero baseline after removing the mean may be skipped.
    if set(z.loc[~z.applicable, "baseline"]) - {"THP1|Training mean"}:
        raise ValueError("Unexpected comparison with zero vector")
    success = bool(bounds(res[MODEL])[1] > 0 and z.loc[z.applicable, "passed"].all())
    return z, success


def run(folder, write):
    vectors, predicted, fits = read()
    matrix, arm = series(folder, EST)
    genes = predicted.index.intersection(vectors.index, sort=False).intersection(
        matrix.columns, sort=False
    )
    if len(genes) < 500:
        raise ValueError("Low gene coverage")
    use = arm != 2
    y = arm[use]
    if np.bincount(y).tolist() != [19, 20]:
        raise ValueError("Unexpected trial sample")
    x = matrix.loc[use, genes].to_numpy(float)
    draws = draw_indices(y)
    contrast = difference(x, y, draws)
    rows = []
    gains = []
    passes = []
    for view in VIEWS:
        p = panel(vectors, predicted, fits, genes, view)
        if not p.index.equals(genes) or not np.isfinite(p.to_numpy()).all():
            raise ValueError("Invalid forecast panel")
        results = {}
        for label in p:
            m = metrics(x, y, draws, contrast, p[label].to_numpy(float))
            item = {
                "view": view,
                "model": label,
                "genes": len(genes),
                "active": sum(y),
                "controls": len(y) - sum(y),
            }
            results[label] = m[:, 0]
            for j, k in enumerate(["cosine", "sign", "higher"]):
                item[k], item[k + "_low"], item[k + "_high"] = bounds(m[:, j])
            rows.append(item)
        vs, passed = compare(results)
        gains.append(vs.assign(view=view))
        passes.append(
            {"view": view, "passes": passed, "primary": view != "response_mean"}
        )
    recorded = pd.DataFrame({"gene": genes, "observed": contrast[0]})
    frame = pd.DataFrame(rows)
    keep = frame.model.isin(
        [
            MODEL,
            CONTEXT,
            "THP1|Fingerprint",
            "THP1|Training mean",
            "A549|Observed",
            "NPC|Observed",
            "inverse|measured",
        ]
    )
    print(frame.loc[keep].round(4).to_string(index=False))
    print(passes)
    save("transfer_observed.csv", recorded, write)
    save("transfer_metrics.csv", frame, write)
    save("transfer_advantages.csv", pd.concat(gains, ignore_index=True), write)
    save("transfer_decision.csv", pd.DataFrame(passes), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    verify(args.folder)
    run(args.folder, args.write)
