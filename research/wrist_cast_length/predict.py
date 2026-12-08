"""Forecast Brazilian alignment from injury features and Finnish outcomes only."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from fit import archive, load_formulation, restore_draws
from sklearn.linear_model import LogisticRegression
from source import FEATURES, baseline, development, inputs, table


def probabilities(classes, weights, targets):
    x = np.vstack(classes)
    y = np.repeat([0, 1], [len(c) for c in classes])
    estimator = LogisticRegression(C=1, max_iter=1000).fit(
        x, y, sample_weight=np.concatenate(weights)
    )
    return estimator.predict_proba(targets)[:, 1]


def forecasts(cache, write):
    torch.set_num_threads(1)
    spec = load_formulation()
    dev = development(cache)
    held = baseline(cache)
    train = [inputs(dev, c) for c in (0, 1)]
    real = [i[0] for i in train]
    mean, sd = np.vstack(real).mean(axis=0), np.vstack(real).std(axis=0)
    real_z = [(x - mean) / sd for x in real]
    target = (held[FEATURES].to_numpy() - mean) / sd
    counts = np.array([len(x) for x in real])
    unit = [np.ones(n) for n in counts]
    report = held[["id", *FEATURES]].copy()
    report["incidence"] = counts[1] / counts.sum()
    report["logistic"] = probabilities(real_z, unit, target)
    report["tilt_only"] = probabilities(
        [x[:, 1:2] for x in real_z], unit, target[:, 1:2]
    )
    support = []
    for variant in spec["variants"]:
        per_step = {}
        for seed in spec["seeds"]:
            generated = {}
            for cls in (0, 1):
                raw, ids, digest = train[cls]
                with np.load(archive(cls, variant, seed)) as a:
                    assert a["input_sha256"].item() == digest
                    np.testing.assert_array_equal(a["train_ids"], ids)
                    np.testing.assert_array_equal(a["mean"], raw.mean(0))
                    np.testing.assert_array_equal(a["sd"], raw.std(0))
                    final, fresh = restore_draws(a, spec, variant, seed)
                    for step, sample in [
                        (750, a["draws_750"]),
                        (1500, a["draws_1500"]),
                        (3000, final),
                        ("fresh", fresh),
                    ]:
                        z = (sample.astype(float) * a["sd"] + a["mean"] - mean) / sd
                        generated.setdefault(step, []).append(z)
                        if step == 3000:
                            for col, feat in enumerate(FEATURES):
                                support.append(
                                    [
                                        variant,
                                        seed,
                                        cls,
                                        feat,
                                        z[:, col].std() / real_z[cls][:, col].std(),
                                    ]
                                )
            for step, synthetic in generated.items():
                weights = [
                    np.repeat(n / len(v), len(v)) for n, v in zip(counts, synthetic)
                ]
                mixed_x = [np.vstack((r, g)) for r, g in zip(real_z, synthetic)]
                mixed_w = [np.r_[r, g] / 2 for r, g in zip(unit, weights)]
                name = f"{variant}_{step}"
                per_step.setdefault(name, []).append(
                    probabilities(mixed_x, mixed_w, target)
                )
                if step == 3000:
                    per_step.setdefault(f"{variant}_generated", []).append(
                        probabilities(synthetic, weights, target)
                    )
        for method, values in per_step.items():
            report[method] = np.mean(values, axis=0)
    older = report.loc[report.age.ge(65)].sort_values(
        ["primary_3000", "id"], ascending=[False, True]
    )
    high = older.head(len(older) // 2).id
    report["primary_half"] = np.where(
        report.age.lt(65), "outside", np.where(report.id.isin(high), "higher", "lower")
    )
    table(report, "forecasts.csv", write)
    table(
        pd.DataFrame(
            support,
            columns=[
                "variant",
                "seed",
                "class",
                "feature",
                "generated_sd_over_real_sd",
            ],
        ),
        "spread.csv",
        write,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    forecasts(a.cache, a.write)
