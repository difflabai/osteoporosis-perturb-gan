"""Compare archived whole-trial predictions with published subgroup results."""
import argparse
import csv
import io
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
METHODS = ("anchor", "no_effect", "gaussian", "empirical", "primary", "challenger")


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def forecasts():
    return {r["drug"]: {m: float(r[m]) for m in METHODS}
            for r in read(HERE.parent / "inputs/forecasts.csv")}


def calculate():
    models = forecasts()
    output = []
    observations = read(HERE / "observed.csv")
    for row in observations:
        control = float(row["placebo_risk"])
        observed = 1000 * (control-float(row["treated_risk"]))
        for method, effect in models[row["drug"]].items():
            # Supply the observed control risk to every forecast on identical terms.
            predicted = 1000 * control * -math.expm1(-effect)
            output.append(dict(group=row["group"], overlapping=row["overlapping"], method=method,
                               observed_per_1000=observed, predicted_per_1000=predicted,
                               absolute_error_per_1000=abs(observed-predicted)))
    younger, older = [r for r in observations if r["overlapping"] == "0"]
    contrasts = [dict(first_group=younger["group"], second_group=older["group"],
                      ratio_of_reported_effects=float(younger["reported_relative_effect"])/float(older["reported_relative_effect"]),
                      lower_joint90=float(younger["lower95"])/float(older["upper95"]),
                      upper_joint90=float(younger["upper95"])/float(older["lower95"]))]
    return {"comparison.csv": output, "contrasts.csv": contrasts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, rows in calculate().items():
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.8g}" if isinstance(v, float) else v for k, v in row.items()})
        target = HERE / name
        result = buffer.getvalue().encode()
        if args.check:
            if result != target.read_bytes():
                raise SystemExit(f"Output differs: {name}")
        else:
            target.write_bytes(result)


if __name__ == "__main__":
    main()
