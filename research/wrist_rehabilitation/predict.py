"""Produce paired, out-of-fold forecasts under both rehabilitation programs."""

import argparse
import csv
import json
from io import StringIO

import numpy as np

from data import FOLDS, ROOT, fold_data

MODELS = (
    "arm_mean",
    "common_slope",
    "separate_slopes",
    "nearest_four",
    "primary",
    "challenger",
)


def simple(xy, treatment, baseline):
    x, y = xy.T
    design = np.column_stack((np.ones(len(y)), x, treatment))
    pooled = np.linalg.lstsq(design, y, rcond=None)[0]
    estimates = {k: [] for k in MODELS[:4]}
    for arm in (0, 1):
        sel = treatment == arm
        xa, ya = x[sel], y[sel]
        intercept, slope = np.linalg.lstsq(
            np.column_stack((np.ones(len(ya)), xa)), ya, rcond=None
        )[0]
        nearest = np.argsort(np.abs(xa - baseline), kind="stable")[:4]
        estimates["arm_mean"].append(ya.mean())
        estimates["common_slope"].append(pooled @ [1, baseline, arm])
        estimates["separate_slopes"].append(intercept + slope * baseline)
        estimates["nearest_four"].append(ya[nearest].mean())
    return {k: np.clip(v, 0, 100) for k, v in estimates.items()}


def make_predictions():
    items = []
    for fold in FOLDS:
        xy, arm, held, digest = fold_data(fold)
        by_variant = {}
        for variant in MODELS[4:]:
            forecasts = []
            for seed in (22, 251):
                fit = json.loads(
                    (ROOT / "fits" / f"fold{fold}-{variant}-{seed}.json").read_text()
                )
                if (
                    fit["training_sha256"] != digest
                    or fit["seed"] != seed
                    or fit["fold"] != fold
                    or fit["variant"] != variant
                    or fit["updates"] != 3000
                    or fit["draws_per_arm"] != 4096
                ):
                    raise ValueError("Frozen fit does not match its training people")
                forecasts.append(
                    {r["record"]: r["dash_by_arm"] for r in fit["forecasts"]}
                )
            by_variant[variant] = forecasts
        for person, baseline, _ in held:
            est = simple(xy, arm, baseline)
            for variant, samples in by_variant.items():
                est[variant] = np.mean([s[person] for s in samples], axis=0)
            for model in MODELS:
                items.append([person, fold, model, *est[model]])
    buf = StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["record", "fold", "model", "conventional_dash", "added_ckc_dash"])
    w.writerows(items)
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    path = ROOT / "predictions.csv"
    content = make_predictions()
    if parser.parse_args().write:
        path.write_text(content)
    elif path.read_text() != content:
        raise ValueError("Patient predictions changed")
