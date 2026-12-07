"""Use the two published ZONE estimates with their distinct denominators."""

from pathlib import Path

from calibrate import read

HERE = Path(__file__).resolve().parent


def shared_rows(outcome):
    raise ValueError(f"Missing freshly fitted shared weights for {outcome}")


def targets(outcome):
    if outcome != "vertebral_fracture":
        raise KeyError(outcome)
    (row,) = [
        r
        for r in read(HERE.parent / "early_visits/visits.csv")
        if r["trial"] == "ZONE" and r["months"] == "12"
    ]
    yield (
        "ZONE Kaplan-Meier",
        [float(row[k]) / 100 for k in ("zoledronic_acid_pct", "placebo_pct")],
    )
    (row,) = read(HERE / "zone_counts.csv")
    yield (
        "ZONE crude sensitivity",
        [int(row[a + "_events"]) / int(row[a + "_n"]) for a in ("active", "placebo")],
    )
