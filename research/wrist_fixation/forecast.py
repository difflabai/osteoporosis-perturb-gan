"""Infer each held patient's six-week MHQ under each randomized procedure."""

import argparse
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from cohort import ARMS, FEATURES, HERE, cohort, training
from fit import archive, load_formulation, restore_draws


def save(name, frame, write):
    path = HERE / (name + ".csv")
    output = frame.to_csv(index=False, float_format="%.8f")
    if write:
        path.write_text(output)
    elif path.read_text() != output:
        raise ValueError(f"{path.name} differs from the recorded results")


def conditional_scores(draws, mean, scale, features):
    queries = (features - mean[:2]) / scale[:2]
    k = math.ceil(len(draws) / 10)
    mhq = draws[:, 2].astype(float) * scale[2] + mean[2]
    scores = []
    for query in queries:
        squared = ((draws[:, :2] - query) ** 2).sum(axis=1)
        nearest = np.argsort(squared, kind="stable")[:k]
        scores.append(np.clip(mhq[nearest].mean(), 0, 100))
    return np.array(scores)


def forecast(cache, write):
    spec = load_formulation()
    held = cohort(cache, "reserved", [])
    features = held[FEATURES].to_numpy()
    data = training(cache)
    individuals, draws_by_person = [], []
    for arm, (raw, ids, digest) in data.items():
        assert not set(ids).intersection(held.studyid)
        coefficients = np.linalg.lstsq(
            np.c_[np.ones(len(raw)), raw[:, :2]], raw[:, 2], rcond=None
        )[0]
        regression = np.clip(np.c_[np.ones(len(held)), features] @ coefficients, 0, 100)
        runs = defaultdict(list)
        for variant in spec["variants"]:
            for seed in spec["seeds"]:
                with np.load(archive(arm, variant, seed)) as model:
                    assert model["input_sha256"].item() == digest
                    np.testing.assert_array_equal(ids, model["train_ids"])
                    orig, fresh = restore_draws(model, spec, variant, seed)
                    checkpoints = {
                        "750": model["draws_750"],
                        "1500": model["draws_1500"],
                        "3000": orig,
                        "fresh": fresh,
                    }
                    for step, draws in checkpoints.items():
                        scores = conditional_scores(
                            draws, model["mean"], model["sd"], features
                        )
                        runs[step].append(scores)
                        draws_by_person.extend(
                            (person, arm, variant, seed, step, score)
                            for person, score in zip(held.studyid, scores)
                        )
        table = held.copy()
        table["candidate"] = arm
        table["arm_mean"] = raw[:, 2].mean()
        table["regression"] = regression
        for step, forecasts in runs.items():
            table["gan_" + step] = np.mean(forecasts, axis=0)
        individuals.append(table)
    pred = pd.concat(individuals).sort_values(["studyid", "candidate"])
    save("patient_forecasts", pred, write)
    readouts = pd.DataFrame(
        draws_by_person,
        columns=["studyid", "candidate", "variant", "seed", "checkpoint", "mhq"],
    )
    save("model_readouts", readouts, write)
    choices = held.copy().set_index("studyid")
    for method in ["arm_mean", "regression", "gan_3000"]:
        wide = pred.pivot(index="studyid", columns="candidate", values=method)
        choices[method] = wide[list(ARMS)].idxmax(axis=1)
    save("choices", choices.reset_index(), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecast(a.cache, a.write)
