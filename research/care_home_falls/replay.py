"""Regenerate final draws from saved weights and independently validate annual targeting scores."""

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from cohort import HERE, features, split
from forecast import PRIMARY, conditional
from score import read

sys.path.insert(0, str(HERE.parent / "replication_priorities" / "risk_readout"))
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    load_formulation,
    seeded_cpu_rng,
)


def replay(cache):
    spec = load_formulation()
    forecasts = pd.read_csv(HERE / "forecasts.csv").set_index("source_row")
    torch.set_num_threads(1)
    for fold in range(4):
        _, test, counts, raw, _ = split(cache, fold)
        for variant in spec["variants"]:
            for seed in spec["seeds"]:
                config = spec["variants"][variant].copy()
                lr = config.pop("lr")
                cpus = os.sched_getaffinity(0)
                with (
                    seeded_cpu_rng(seed),
                    np.load(
                        HERE / "weights" / f"{fold}-{variant}-{seed}.npz"
                    ) as archive,
                ):
                    model = ConditionalPGAN(
                        raw.shape[1],
                        1,
                        seed,
                        recipe_name=spec["recipe"],
                        learning_rate=lr,
                        settings=TrainingSettings(**spec["settings"], **config),
                    )
                    os.sched_setaffinity(0, cpus)
                    for prefix, module in [
                        ("generator", model.G),
                        ("critic", model.D),
                        ("prior", model.prior),
                    ]:
                        state = {}
                        for k in module.state_dict():
                            v = archive[f"{prefix}.{k}"]
                            state[k] = (
                                json.loads(v.item())
                                if k.endswith("_extra_state")
                                else torch.from_numpy(v)
                            )
                        module.load_state_dict(state)
                    (noise,) = (
                        m
                        for m in model.prior.modules()
                        if isinstance(m, NormalNoiseManipulator)
                    )
                    noise.sigma = spec["draw_jitter"]
                    draws = model.sample(0, 4096, seed=8003 + seed).astype(np.float32)
                    np.testing.assert_array_equal(draws, archive["draws_3000"])
                    mu, sd = archive["mean"], archive["sd"]
                    risk = conditional(
                        draws,
                        (features(test) - mu[:-1]) / sd[:-1],
                        counts.max(),
                        mu[-1],
                        sd[-1],
                    )
                    np.testing.assert_allclose(
                        risk,
                        forecasts.loc[test.index, f"{variant}_{seed}_3000"],
                        rtol=1e-9,
                    )


def check_scores(cache):
    data, pred = read(cache)
    scores = pd.read_csv(HERE / "annual_scores.csv")
    for row in scores.itertuples():
        idx = data.index[data.YEAR_T == row.year]
        ranks = pred.loc[idx, row.method].copy()
        if row.method == "random":
            ranks[:] = 0
        low = ranks.rank(ascending=False, method="min")
        high = ranks.rank(ascending=False, method="max")
        share = ((row.slots - low + 1) / (high - low + 1)).clip(0, 1)
        y = data.loc[idx, "FALL_COUNT_NEXT_YEAR"]
        np.testing.assert_allclose(share.sum(), row.slots, atol=1e-9)
        np.testing.assert_allclose(share @ y, row.fall_events, rtol=1e-8)
        np.testing.assert_allclose(
            share @ (y >= 2).astype(int), row.recurrent_fallers, rtol=1e-8
        )
    counts = (
        pd.read_csv(HERE / "policy_scores.csv")
        .query("period=='all' and budget==0.25")
        .set_index("method")
    )
    intervals = pd.read_csv(HERE / "paired_intervals.csv").set_index("reference")
    for method in intervals.index:
        np.testing.assert_allclose(
            counts.loc[PRIMARY, "fall_events"] - counts.loc[method, "fall_events"],
            intervals.loc[method, "difference_events"],
            atol=1e-6,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    a = p.parse_args()
    replay(a.cache)
    check_scores(a.cache)
    print(
        "Reproduced all 16 final model draws, individual forecasts and annual allocation scores."
    )
