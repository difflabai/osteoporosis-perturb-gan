"""Post-hoc sensitivity: restore the training arm means to the primary model."""

import argparse
import json

import numpy as np
from data import FOLDS, ROOT, fold_data, record


def means_at(draws, baselines):
    indices = np.argsort(
        np.abs(baselines[:, None] - draws[None, :, 0]), axis=1, kind="stable"
    )[:, :410]
    return np.clip(draws[indices, 1].mean(axis=1, dtype=np.float64), 0, 100)


def corrected():
    output = {}
    for fold in FOLDS:
        training, assignment, held, _ = fold_data(fold)
        actual = []
        for seed in (22, 251):
            key = f"fold{fold}-primary-{seed}"
            with np.load(ROOT / "weights" / f"{key}.npz", allow_pickle=False) as arrays:
                draws = arrays["draws_on_dash_scale"]
                by_arm = []
                for i in (0, 1):
                    local = training[assignment == i]
                    offset = float(
                        (local[:, 1] - means_at(draws[i], local[:, 0])).mean()
                    )
                    frozen = json.loads((ROOT / "fits" / f"{key}.json").read_text())[
                        "forecasts"
                    ]
                    before = np.array([r["dash_by_arm"][i] for r in frozen])
                    if [r["record"] for r in frozen] != [r[0] for r in held]:
                        raise ValueError("Mismatched held patients")
                    by_arm.append(np.clip(before + offset, 0, 100))
                actual.append(np.stack(by_arm, axis=1))
        for patient, gains in zip(held, np.mean(actual, axis=0), strict=True):
            output[patient[0]] = gains.tolist()
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record(ROOT / "calibrated_forecasts.json", corrected(), p.parse_args().write)
