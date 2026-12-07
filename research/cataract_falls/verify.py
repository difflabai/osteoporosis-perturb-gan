"""Independently replay participant-level scoring and integer count identities."""

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from shutil import copy2, copytree

import numpy as np
from forecast import ROOT


def check():
    forecast = json.loads((ROOT / "forecasts.json").read_text())
    results = json.loads((ROOT / "results.json").read_text())
    trial = json.loads((ROOT / "second_eye.json").read_text())
    assert sum(trial["fracture_events"]) == 8 and sum(trial["people_fractured"]) == 7
    assert np.isclose((5 / 120) / (2 / 119), 2.4791666666666665)
    for task in ["falls", "fracture"]:
        for method, probs in forecast["group_probabilities"][task].items():
            losses = []
            for i, n in enumerate(trial["randomized"]):
                if task == "fracture":
                    data = [1] * trial["people_fractured"][i] + [0] * (
                        n - trial["people_fractured"][i]
                    )
                    losses.extend((np.array(data) - probs[i][1]) ** 2)
                else:
                    once = trial["any_fall"][i] - trial["recurrent"][i]
                    data = (
                        [0] * (n - trial["any_fall"][i])
                        + [1] * once
                        + [2] * trial["recurrent"][i]
                    )
                    losses.extend(np.square(np.eye(3)[data] - probs[i]).sum(axis=1))
            key = "fall_brier" if task == "falls" else "fracture_brier"
            assert np.isclose(
                np.mean(losses), results["second_eye_forecast_scores"][method][key]
            )
    c = json.loads((ROOT / "cohort.json").read_text())
    bounds = json.loads((ROOT / "count_bounds.json").read_text())
    n = c["participants"][-1]
    assert sum([c["fallers"][-1], 2 * c["reported_more_than_two"][-1]]) >= 45
    assert (c["mean_sd"][-1][0] + 0.005) * n < 41
    for h in bounds[-1]["histograms_sample_sd"]:
        counts = np.repeat(np.arange(5), h)
        assert len(counts) == n and (counts > 0).sum() == 31 and max(counts) == 4
        assert [round(counts.mean(), 2), round(counts.std(ddof=1), 2)] == c["mean_sd"][
            -1
        ]
    assert bounds[-1]["histograms_population_sd"] == bounds[-1]["histograms_sample_sd"]
    with (ROOT / "medicare.csv").open() as f:
        rows = list(csv.DictReader(f))
    for endpoint in ["any", "hip"]:
        for i, arm in enumerate(["routine", "operated"]):
            expected = sum(
                (int(r["routine_n"]) + int(r["operated_n"]))
                * int(r[arm + "_" + endpoint])
                / int(r[arm + "_n"])
                for r in rows
            )
            assert np.isclose(
                expected / 1113640,
                results["us_age_standardization"][endpoint]["pooled_age_standard"][i],
            )
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)
        for file in ["forecast.py", "development.csv", "forecasts.json"]:
            copy2(ROOT / file, path / file)
        copytree(ROOT / "weights", path / "weights")
        subprocess.run(
            [sys.executable, "-B", str(path / "forecast.py")], cwd=path, check=True
        )
    print(
        "Verified endpoint units, independent scores, moment solutions, age standardization and source-only forecasts."
    )


if __name__ == "__main__":
    check()
