"""Refit the frozen vertebral model after matching one HORIZON row to imaging."""

import argparse
import csv
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source-repo",
        required=True,
        type=Path,
        help="Osteoporosis repository containing the pinned source commit",
    )
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    commit = "44e6eacaf4e7dfc086a656d30443b8d6628d51de"
    study = "research/patient_outcomes"
    files = [
        "fit.py",
        "prepare.py",
        "forecast.py",
        "alz_harness.py",
        "formulation.json",
        "trials.csv",
        "development.csv",
    ]
    with tempfile.TemporaryDirectory() as work:
        directory = Path(work)
        for file in files:
            (directory / file).write_bytes(
                subprocess.check_output(
                    [
                        "git",
                        "-C",
                        str(args.source_repo),
                        "show",
                        f"{commit}:{study}/{file}",
                    ]
                )
            )
        sys.path.insert(0, work)
        import fit
        import forecast
        import pandas as pd
        from prepare import contrasts

        # Preserve the development set, its original row order, and its split.
        source = directory / "development.csv"
        original_lines = source.read_text().splitlines(keepends=True)
        raw = pd.read_csv(directory / "trials.csv")
        name = "HORIZON-PFT (Black 2007)"
        arm_counts = ["events", "total", "control_events", "control_total"]
        horizon = raw.loc[raw.study == name].copy()
        if horizon[arm_counts].values.tolist() != [[19, 3875, 84, 3861]]:
            raise ValueError("Unexpected original HORIZON clinical fracture counts")
        horizon.loc[:, arm_counts] = [92, 2822, 310, 2853]
        replacement, _ = contrasts(horizon)
        hits = [
            i
            for i, line in enumerate(original_lines)
            if next(csv.reader([line]))[1] == name
        ]
        if len(hits) != 1:
            raise ValueError("Expected exactly one HORIZON development row")
        original_lines[hits[0]] = replacement.to_csv(index=False, header=False)
        source.write_text("".join(original_lines))
        rows = []
        for variant in fit.FORMULATION["variants"]:
            for seed in fit.FORMULATION["seeds"]:
                fit.run(variant, seed, replay=False, study_dir=directory)
                fit.run(variant, seed, replay=True, study_dir=directory)
                run = json.loads(
                    (directory / "fits" / f"{variant}-{seed}.json").read_text()
                )
                rows.append(
                    [
                        variant,
                        seed,
                        run["release"],
                        run["updates"],
                        run["development_sha256"],
                        f"{run['forecast']['BP']:.10f}",
                    ]
                )
        forecast.main(directory)
        with (directory / "forecasts.csv").open(newline="") as stream:
            bp = next(row for row in csv.DictReader(stream) if row["condition"] == "BP")
        table(
            ROOT / "refits.csv",
            [
                "variant",
                "seed",
                "release",
                "updates",
                "development_sha256",
                "BP_log_risk_ratio",
            ],
            rows,
            args.write,
        )
        table(
            ROOT / "imaging_sensitivity.csv",
            ["method", "risk_ratio"],
            [
                (method, f"{math.exp(float(bp[method])):.8f}")
                for method in ("null", "pooled", "shrinkage", "primary", "challenger")
            ],
            args.write,
        )


if __name__ == "__main__":
    main()
