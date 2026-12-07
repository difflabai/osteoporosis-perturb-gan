"""Evaluate archived forecasts against external clinical cohorts."""
import argparse
import csv
import io
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(newline="") as source:
        return list(csv.DictReader(source))


def calculate():
    forecasts = {r["drug"]: r for r in read("../inputs/forecasts.csv")}
    cohorts = read("cohorts.csv")
    result, matched = [], []
    counts = read("matched_counts.csv")
    for method in ("anchor", "no_effect", "gaussian", "empirical", "primary", "challenger"):
        # Archived effects are negative log fracture risk ratios versus placebo.
        rr = math.exp(float(forecasts["Alendronate"][method])-float(forecasts["Risedronate"][method]))
        for row in cohorts:
            projected = observed = ""
            if row["alendronate_12mo_risk"]:
                control = float(row["alendronate_12mo_risk"])
                projected = 1000*(control*rr-control)
                observed = 1000*(float(row["risedronate_12mo_risk"])-control)
            result.append(dict(method=method, study=row["study"], population=row["population"],
                               predicted_risk_ratio=rr, reported_measure=row["measure"],
                               reported_adjusted_relative_effect=float(row["risedronate_vs_alendronate"]),
                               projected_excess_per_1000=projected, observed_excess_per_1000=observed))
        for row in counts:
            n = int(row["matched_pairs"])
            a, r = int(row["alendronate_hip_cases"]), int(row["risedronate_hip_cases"])
            projected = 1000*(rr-1)*a/n
            observed = 1000*(r-a)/n
            matched.append(dict(method=method, province=row["province"], group=row["group"],
                                observed_excess_per_1000=observed, projected_excess_per_1000=projected,
                                absolute_error_per_1000=abs(projected-observed)))
    return {"comparisons.csv": result, "matched_results.csv": matched}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for filename, rows in calculate().items():
        stream = io.StringIO(newline="")
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in row.items()})
        result = stream.getvalue().encode()
        path = ROOT / filename
        if args.check:
            if path.read_bytes() != result:
                raise SystemExit(f"Output differs: {filename}")
        else:
            path.write_bytes(result)


if __name__ == "__main__":
    main()
