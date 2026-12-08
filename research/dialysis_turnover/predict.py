"""Restore both biopsy-class generators and freeze held histology review priorities."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import BINARY, FEATURES, baseline, inputs, outcomes, source, table
from fit import archive, load_formulation, restore_draws
from sklearn.linear_model import LogisticRegression


def allocate(score, k):
    score = np.round(np.asarray(score, dtype=float), 12)
    edge = np.partition(score, -k)[-k]
    above, tied = score > edge, score == edge
    return above + tied * ((k - above.sum()) / tied.sum())


def probability(x, y, target, weights=None):
    model = LogisticRegression(C=1, max_iter=1000, tol=1e-9)
    model.fit(x, y, sample_weight=weights)
    return model.predict_proba(target)[:, 1]


def decode(draw, saved, observed):
    low, high = observed.min(0), observed.max(0)
    varying = high > low
    result = np.broadcast_to(low, (len(draw), len(low))).copy()
    result[:, varying] = np.clip(
        draw.astype(float) * saved["sd"] + saved["mean"], low[varying], high[varying]
    )
    for col in BINARY:
        j = FEATURES.index(col)
        result[:, j] = result[:, j] >= 0.5
    return result


def forecasts(dev, held):
    x = dev[FEATURES].to_numpy(float)
    y = dev.low_turnover.to_numpy(int)
    mean, scale = x.mean(0), x.std(0)
    assert (scale > 0).all()
    real = (x - mean) / scale
    target = (held[FEATURES].to_numpy(float) - mean) / scale
    j = FEATURES.index("log_pth")
    result = pd.DataFrame(
        {
            "id": held.id.to_numpy(),
            "incidence": y.mean(),
            "logistic": probability(real, y, target),
            "pth_only": probability(real[:, [j]], y, target[:, [j]]),
        }
    )
    rates = dev.groupby("stratum").low_turnover.agg(["sum", "count"])
    result["stratum"] = held.stratum.map(
        (rates["sum"] + 1) / (rates["count"] + 2)
    ).to_numpy()
    spec = load_formulation()
    for variant in spec["variants"]:
        by_step = {}
        for seed in spec["seeds"]:
            synthetic = {}
            for cls in (0, 1):
                raw, ids, digest = inputs(dev, cls)
                with np.load(archive(cls, variant, seed)) as saved:
                    assert saved["input_sha256"].item() == digest
                    np.testing.assert_array_equal(ids, saved["train_ids"])
                    np.testing.assert_array_equal(raw.mean(0), saved["mean"])
                    final, fresh = restore_draws(saved, spec, variant, seed)
                    for step, draw in [
                        (750, saved["draws_750"]),
                        (1500, saved["draws_1500"]),
                        (3000, final),
                        ("fresh", fresh),
                    ]:
                        values = decode(draw, saved, x[y == cls])
                        synthetic.setdefault(step, []).append((values - mean) / scale)
            for step, (negative, positive) in synthetic.items():
                labels = np.r_[y, np.zeros(len(negative)), np.ones(len(positive))]
                weights = (
                    0.5
                    * np.r_[
                        np.ones(len(x)),
                        np.full(len(negative), sum(y == 0) / len(negative)),
                        np.full(len(positive), y.sum() / len(positive)),
                    ]
                )
                assert np.isclose(weights.sum(), len(y)) and np.isclose(
                    weights @ labels, y.sum()
                )
                p = probability(
                    np.vstack((real, negative, positive)), labels, target, weights
                )
                by_step.setdefault(step, []).append(p)
        for step, pair in by_step.items():
            result[f"{variant}_{step}"] = np.mean(pair, axis=0)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    torch.set_num_threads(1)
    path = source(args.cache)
    base = baseline(path)
    dev = outcomes(path, base.loc[base.dev])
    held = base.loc[~base.dev].reset_index(drop=True)
    risk = forecasts(dev, held)
    table(risk, "forecasts.csv", args.write)
    rows = []
    for group, selected, k in [
        ("pth_ge130", held.pth >= 130, 6),
        ("all", np.ones(len(held), bool), 12),
    ]:
        score = risk.loc[selected].set_index("id").copy()
        fallback = held.loc[selected].set_index("id").loc[score.index]
        score["lowest_ap"] = -fallback.ap
        score["lowest_pth"] = -fallback.pth
        for method in score:
            weight = allocate(score[method], k)
            rows.extend(
                zip(
                    [group] * len(score),
                    score.index,
                    [method] * len(score),
                    score[method],
                    weight,
                    strict=True,
                )
            )
    table(
        pd.DataFrame(rows, columns=["group", "id", "method", "score", "review"]),
        "reviews.csv",
        args.write,
    )
