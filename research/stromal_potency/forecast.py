"""Freeze early forecasts or the subsequently available day-14 assay ranks."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import design, outcomes, table, training
from fit import archive, load_formulation, restore_draws
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler


def ranking(frame):
    ranked = (
        frame.dropna(subset=["score"])
        .sort_values(["method", "score", "Donor"], ascending=[True, False, True])
        .copy()
    )
    ranked["rank"] = ranked.groupby("method").cumcount() + 1
    return ranked


def neighbors(coords, values, query, count):
    return np.array(
        [
            values[np.argsort(np.abs(coords - value), kind="stable")[:count]].mean()
            for value in query
        ]
    )


def early(cache, write):
    torch.set_num_threads(1)
    spec = load_formulation()
    raw, ids, digest = training(cache)
    held = design(cache).query("Implant == 1").sort_values("Donor")
    query = held.ALP.to_numpy()
    scaler = StandardScaler().fit(raw[:, :1])
    ridge = Ridge(alpha=1).fit(scaler.transform(raw[:, :1]), raw[:, 1])
    forecasts = {
        "training_mean": np.full(len(query), raw[:, 1].mean()),
        "ridge": ridge.predict(scaler.transform(query[:, None])),
        "nearest5": neighbors(raw[:, 0], raw[:, 1], query, 5),
    }
    for variant in spec["variants"]:
        ensemble = {}
        for seed in spec["seeds"]:
            with np.load(archive(variant, seed)) as a:
                np.testing.assert_array_equal(a["train_ids"], ids)
                assert a["input_sha256"].item() == digest
                old, fresh = restore_draws(a, spec, variant, seed)
                draws = {
                    "750": a["draws_750"],
                    "1500": a["draws_1500"],
                    "3000": old,
                    "fresh": fresh,
                }
                for step, sample in draws.items():
                    query_z = (query - a["mean"][0]) / a["sd"][0]
                    estimate = neighbors(
                        sample[:, 0].astype(float),
                        sample[:, 1].astype(float),
                        query_z,
                        128,
                    )
                    values = estimate * a["sd"][1] + a["mean"][1]
                    ensemble.setdefault(step, []).append(values)
        forecasts.update(
            {f"{variant}_{k}": np.mean(v, axis=0) for k, v in ensemble.items()}
        )

    scores = {
        **forecasts,
        "direct_ALP": query,
        "ITGA11": held.MFI_ITGA11.where(held.ITGA11.eq(1)),
    }
    records = []
    for method, values in scores.items():
        records.append(
            pd.DataFrame({"Donor": held.Donor, "method": method, "score": values})
        )
    rows = pd.concat(records, ignore_index=True)
    table("early_scores.csv", rows.sort_values(["method", "Donor"]), write)
    table("early_ranks.csv", ranking(rows[rows.method != "training_mean"]), write)
    support = held[["Donor", "ALP"]].assign(
        training_min=raw[:, 0].min(), training_max=raw[:, 0].max()
    )
    table("support.csv", support, write)


def late(cache, write):
    observed = (
        outcomes(cache, 1, "AZR")
        .rename(columns={"AZR": "score"})
        .assign(method="direct_AZR")
    )
    assert len(observed) == 8 and observed.score.notna().all()
    table("day14_ranks.csv", ranking(observed), write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["early", "day14"])
    parser.add_argument("cache", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    (early if args.stage == "early" else late)(args.cache, args.write)
