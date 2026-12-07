"""Independent checks of clinical effects, hidden outcomes and forecast scores."""

import csv
import json
from unittest.mock import patch

import numpy as np
from data import ARMS, FOLDS, ROOT, fold_data, rows
from predict import MODELS


def main():
    people = rows()
    r = json.loads((ROOT / "results.json").read_text())
    result = r["recovery"]
    a = np.array([ARMS.index(d["arm"]) for d in people])
    y = np.array([float(d["dash_after"]) for d in people])
    x = np.array([float(d["dash_before"]) for d in people])
    X = np.column_stack((np.ones(len(x)), x))
    residuals = lambda z: z - X @ np.linalg.lstsq(X, z, rcond=None)[0]
    ra = residuals(a)
    assert np.isclose(
        -ra @ residuals(y) / (ra @ ra),
        result["baseline_adjusted_dash_benefit"]["estimate"],
    )
    count = [
        sum(
            float(p["dash_before"]) - float(p["dash_after"]) >= 10
            and float(p["pain_before"]) - float(p["pain_after"]) >= 2
            for p in people
            if p["arm"] == arm
        )
        for arm in ARMS
    ]
    assert count == [11, 20] == result["both"]["counts"]
    assert sum(v["matching_sds_of_six"] for v in r["source_audit"].values()) == 0
    for fold in FOLDS:
        xy, labels, test, digest = fold_data(fold)
        hidden = [
            dict(p, dash_after="withheld") if int(p["fold"]) == fold else dict(p)
            for p in people
        ]
        with patch("data.rows", return_value=hidden):
            x2, a2, t2, d2 = fold_data(fold)
        assert (
            np.array_equal(xy, x2)
            and np.array_equal(labels, a2)
            and test == t2
            and digest == d2
        )
        for seed in (22, 251):
            with (
                np.load(ROOT / "weights" / f"fold{fold}-primary-{seed}.npz") as one,
                np.load(ROOT / "weights" / f"fold{fold}-challenger-{seed}.npz") as two,
            ):
                assert set(one.files) == set(two.files) and all(
                    np.array_equal(one[k], two[k]) for k in one.files
                )
    with (ROOT / "predictions.csv").open() as f:
        forecast = {
            (row["model"], row["record"]): [
                float(row["conventional_dash"]),
                float(row["added_ckc_dash"]),
            ]
            for row in csv.DictReader(f)
        }
    calibrated = json.loads((ROOT / "calibrated_forecasts.json").read_text())
    for p, v in calibrated.items():
        forecast["calibrated_primary", p] = v
    for name in (*MODELS, "calibrated_primary"):
        arm_predictions = np.array([forecast[name, p["record"]] for p in people])
        direct = np.choose(a, arm_predictions.T)
        assert np.isclose(abs(direct - y).mean(), r["forecast_scores"][name]["mae"])
        for burden in (0, 5, 10):
            decision = arm_predictions[:, 0] - arm_predictions[:, 1] >= burden
            predicted_loss = 0
            for i, p in enumerate(people):
                d = int(decision[i])
                mu = forecast["common_slope", p["record"]]
                predicted_loss += mu[d] + burden * d
                if a[i] == d:
                    predicted_loss += 2 * (y[i] - mu[d])
            saved = r["policy_at_addon_burden"][str(burden)]["rules"][name]
            assert saved["assigned_addon"] == sum(decision)
            assert np.isclose(saved["estimated_loss"], predicted_loss / len(people))
    print(
        "Verified held-out masking, trial effects, source discrepancies, forecasts and treatment rules."
    )


if __name__ == "__main__":
    main()
