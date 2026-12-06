"""Freeze one-year arm risks without access to the Asian trial counts."""

import argparse
import json
import sys
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import read, shifted_risks, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    source = read(ROOT / "development.csv")
    arms = [r["arm"] for r in source]
    totals = [int(r["evaluable"]) for r in source]
    events = [int(r["events"]) for r in source]
    risks = {
        "direct MORE": [e / n for e, n in zip(events, totals, strict=True)],
        "zero difference": [sum(events) / sum(totals)] * len(arms),
    }
    draws = read(ROOT / "draws.csv")
    values = {(r["setting"], int(r["seed"]), r["arm"]): r for r in draws}
    spec = json.loads((ROOT.parent / "inputs/formulation.json").read_text())
    expected = {
        (s, k, a) for s in spec["variants"] for k in spec["seeds"] for a in arms
    }
    if set(values) != expected or len(values) != len(draws):
        raise ValueError("Incomplete or duplicate source fits")
    for setting in spec["variants"]:
        for kind in ("hard", "continuous"):
            risks[f"{setting} {kind}"] = [
                mean(float(values[setting, k, a][kind]) for k in spec["seeds"])
                for a in arms
            ]
        risks[f"{setting} calibrated"] = shifted_risks(
            risks[f"{setting} continuous"], totals, sum(events)
        )
    records = [
        (m, a, f"{p:.12f}")
        for m, pp in risks.items()
        for a, p in zip(arms, pp, strict=True)
    ]
    table(ROOT / "forecasts.csv", ["method", "arm", "probability"], records, args.write)


if __name__ == "__main__":
    main()
