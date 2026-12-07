"""External fracture-risk forecasts and the five-year vascular–skeletal tradeoff."""

import argparse
import json

import numpy as np
from data import CONDITIONS, ROOT, STUDIES, read_source, record, training_data


def predicted(held, variant):
    _, _, digests = training_data(held)
    draws = []
    for seed in (22, 251):
        fit = json.loads((ROOT / "fits" / f"{held}-{variant}-{seed}.json").read_text())
        if (
            fit["source_sha256"] != digests
            or fit["held_study"] != held
            or fit["seed"] != seed
            or fit["variant"] != variant
            or tuple(fit["conditions"]) != CONDITIONS
            or fit["draws"] != 4096
        ):
            raise ValueError("Fit was not made on the designated source")
        counts = np.array(fit["fracture_draws"])
        if counts.shape != (4,) or np.any(counts < 0) or np.any(counts > fit["draws"]):
            raise ValueError("Invalid forecast counts")
        draws.append(counts / fit["draws"])
    return np.mean(draws, axis=0)


def score(forecast, observed):
    risks = forecast.reshape(2, 2)
    actual = observed.reshape(2, 2)
    local = []
    for (control, drug), (held_control, held_drug) in zip(risks, actual, strict=True):
        if control == 0:
            local.append(None)
        else:
            rr = drug / control
            calibrated = min(1, held_control * rr)
            local.append(
                {
                    "external_rr": rr,
                    "drug_risk": calibrated,
                    "absolute_error": abs(calibrated - held_drug),
                }
            )
    return {
        "forecast": forecast.tolist(),
        "mean_brier": np.mean(
            observed * (1 - forecast) ** 2 + (1 - observed) * forecast**2
        ),
        "mean_absolute_error": np.mean(np.abs(observed - forecast)),
        "risk_differences": (risks[:, 1] - risks[:, 0]).tolist(),
        "absolute_difference_errors": np.abs(
            (risks[:, 1] - risks[:, 0]) - (actual[:, 1] - actual[:, 0])
        ).tolist(),
        "conditional_on_local_placebo": local,
    }


def tradeoff(group):
    vascular = group["Stroke or MI"]
    benefit = -vascular["difference_points"]
    lower_b, upper_b = [-z for z in reversed(vascular["difference_ci95_points"])]
    result = {}
    for name in ("Fracture", "Serious fracture"):
        endpoint = group[name]
        harm = endpoint["difference_points"]
        lower_h, upper_h = endpoint["difference_ci95_points"]
        result[name] = {
            "vascular_events_avoided_per_100": benefit,
            "fractures_added_per_100": harm,
            "extra_fractures_per_vascular_event_avoided": harm / benefit,
            "break_even_fracture_weight": benefit / harm,
            "weighted_balance_per_100": {
                str(w): {
                    "point": benefit - w * harm,
                    "marginal_95_rectangle": [
                        lower_b - w * upper_h,
                        upper_b - w * lower_h,
                    ],
                }
                for w in (0.25, 0.5, 1, 2)
            },
        }
    return result


def evaluate():
    outputs = {}
    for held in STUDIES:
        (source,) = [s for s in STUDIES if s != held]
        empirical, _ = read_source(source)
        observed, _ = read_source(held)
        forecasts = {
            "source_frequency": empirical,
            "same_as_source_placebo": np.repeat(empirical[::2], 2),
            **{v: predicted(held, v) for v in ("primary", "challenger")},
        }
        outputs[held] = {
            "observed": observed.tolist(),
            "observed_risk_differences": (observed[1::2] - observed[::2]).tolist(),
            "forecasts": {k: score(v, observed) for k, v in forecasts.items()},
        }
    iris = json.loads((ROOT / "sources/iris.json").read_text())
    times = {}
    for t, ranges in iris["landmarks_months_low_central_high"].items():
        rows = []
        for placebo, drug in zip(ranges[::2], ranges[1::2], strict=True):
            rows.append(
                [drug[0] - placebo[2], drug[1] - placebo[1], drug[2] - placebo[0]]
            )
        times[t] = rows
    d = json.loads((ROOT / "sources/proactive.json").read_text())
    men = [
        n_d / d["arm_sizes"][1] - n_c / d["arm_sizes"][0]
        for n_d in d["possible_counts"][1]
        for n_c in d["possible_counts"][0]
    ]
    groups = json.loads((ROOT / "sources/risk_score.json").read_text())["strata"]
    return {
        "conditions": CONDITIONS,
        "held_trials": outputs,
        "iris_difference_by_months_low_central_high": times,
        "proactive_male_rounding_difference_range": [min(men), max(men)],
        "five_year_tradeoff": {k: tradeoff(v) for k, v in groups.items()},
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record(ROOT / "results.json", evaluate(), p.parse_args().write)
