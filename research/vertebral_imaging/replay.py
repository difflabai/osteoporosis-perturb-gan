"""Regenerate class densities from the saved generators, then draw with independent noise."""

import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from inputs import HERE, cohorts, save
from priorities import allocation, coordinates, infer, load_formulation, prob
from scipy.special import logsumexp

# The forecast module loads the current shared ALZ implementation.
# isort: split
from train import (
    ConditionalPGAN,
    NormalNoiseManipulator,
    TrainingSettings,
    seeded_cpu_rng,
)


def replay(cache, write):
    train, target = cohorts(cache)
    _, z, m, s, h = coordinates(train, target)
    prior = train.positive.mean()
    spec = load_formulation()
    expected = pd.read_csv(HERE / "priorities.csv")
    rows = []
    cpus = os.sched_getaffinity(0)
    for variant in spec["variants"]:
        logs = {0: [[], []], 1: [[], []]}
        for label in (0, 1):
            for seed in spec["seeds"]:
                cfg = spec["variants"][variant].copy()
                lr = cfg.pop("lr")
                with (
                    np.load(
                        HERE / "weights" / f"class{label}-{variant}-{seed}.npz"
                    ) as a,
                    seeded_cpu_rng(seed),
                ):
                    model = ConditionalPGAN(
                        3,
                        1,
                        seed,
                        recipe_name=spec["recipe"],
                        learning_rate=lr,
                        settings=TrainingSettings(**spec["settings"], **cfg),
                    )
                    os.sched_setaffinity(0, cpus)
                    for name, module in [
                        ("generator", model.G),
                        ("critic", model.D),
                        ("prior", model.prior),
                    ]:
                        state = {}
                        for key, default in module.state_dict().items():
                            v = a[f"{name}.{key}"]
                            state[key] = (
                                torch.from_numpy(v.copy())
                                if torch.is_tensor(default)
                                else json.loads(v.item())
                            )
                        module.load_state_dict(state)
                    (noise,) = (
                        x
                        for x in model.prior.modules()
                        if isinstance(x, NormalNoiseManipulator)
                    )
                    noise.sigma = spec["draw_jitter"]
                    for i, sample_seed in enumerate((8003 + seed, 9003 + seed)):
                        draws = model.sample(0, 4096, seed=sample_seed).astype(
                            np.float32
                        )
                        if i == 0:
                            np.testing.assert_array_equal(draws, a["draws_3000"])
                        else:
                            assert not np.array_equal(draws, a["draws_3000"])
                        logs[i][label].append(infer(draws, a, z, m, s, h))
        old = (
            expected[expected.method == f"{variant}_3000"]
            .set_index("SEQN")
            .loc[target.index]
        )
        scores = [
            prob([logsumexp(v, axis=0) - np.log(len(v)) for v in logs[i]], prior)
            for i in (0, 1)
        ]
        np.testing.assert_allclose(old.score, scores[0], atol=1e-10)
        new = allocation(scores[1], len(target) // 4)
        rows.append(
            {
                "variant": variant,
                "mean_absolute_probability_shift": abs(scores[1] - scores[0]).mean(),
                "max_probability_shift": abs(scores[1] - scores[0]).max(),
                "quarter_slots_replaced": abs(old.quarter - new).sum() / 2,
            }
        )
    save(pd.DataFrame(rows), "fresh_inference.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    torch.set_num_threads(1)
    replay(a.cache, a.write)
