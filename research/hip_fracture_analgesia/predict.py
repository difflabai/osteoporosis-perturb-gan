"""Make one cross-fitted prediction under each trial strategy for each participant."""

import argparse

import numpy as np
from source import ROOT, record
from study import ARMS, participants, training


def match_marginals(draws, observed):
    mapped = np.empty_like(draws)
    for i in range(draws.shape[1]):
        _, inverse, counts = np.unique(
            draws[:, i], return_inverse=True, return_counts=True
        )
        # Empirical quantile at the midpoint of the tied rank interval.
        q = (counts.cumsum() - 0.5 * counts) / len(draws)
        indices = (q[inverse] * len(observed)).astype(int)
        mapped[:, i] = np.sort(observed[:, i])[indices]
    return mapped


def smooth(y, weights):
    return (1 + weights @ y) / (2 + weights.sum())


def success(values):
    return (values[:, 1] < 3.5) & (values[:, 2] < 0.5)


def predict_fold(people, fold):
    _, labels, values = training(people, fold)
    test = [p for p in people if p["fold"] == fold]
    predicted = [
        {"row": p["row"], "fold": fold, "arm": p["arm"], "predictions": {}}
        for p in test
    ]
    for arm, name in enumerate(ARMS):
        observed = values[labels == arm]
        bundles = {}
        for variant in ("primary", "challenger"):
            samples = []
            for seed in (22, 251):
                with np.load(
                    ROOT / "weights" / f"fold{fold}-{variant}-{seed}.npz",
                    allow_pickle=False,
                ) as archive:
                    samples.append(archive["draws"][arm])
            bundles[variant + "_raw"] = samples
            bundles[variant + "_mapped"] = [
                match_marginals(a, observed) for a in samples
            ]
        response = success(observed)
        for p, row in zip(test, predicted, strict=True):
            baseline = p["movement_pain"][0]
            w = np.exp(-0.5 * (observed[:, 0] - baseline) ** 2)

            result = {
                "arm_rate": (1 + response.sum()) / (2 + len(observed)),
                "local_joint": smooth(response, w),
                "local_independence": smooth(observed[:, 1] <= 3, w)
                * smooth(observed[:, 2] == 0, w),
            }
            for method, drawsets in bundles.items():
                estimates = []
                for draws in drawsets:
                    logw = -0.5 * (draws[:, 0] - baseline) ** 2
                    weights = np.exp(logw - logw.max())
                    estimates.append(np.average(success(draws), weights=weights))
                result[method] = np.mean(estimates)
            row["predictions"][name] = result
    return predicted


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    rows = participants()
    res = [pred for f in range(5) for pred in predict_fold(rows, f)]
    record(
        "predictions.json", sorted(res, key=lambda r: r["row"]), p.parse_args().write
    )
