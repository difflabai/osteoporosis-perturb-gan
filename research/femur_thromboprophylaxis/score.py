"""Score frozen forecasts, contrast uncertainty, and the stated randomization scheme."""

import argparse
import csv
import json
from itertools import permutations
from pathlib import Path

import numpy as np
from statsmodels.stats.proportion import confint_proportions_2indep

ROOT = Path(__file__).resolve().parent


def score_forecasts(forecasts, targets):
    by_model = {}
    for outcome, (risks, difference) in targets.items():
        for name, prediction in forecasts[outcome].items():
            preds = 100 * np.array(prediction)
            arm_error = preds - np.asarray(risks)
            error = float(preds[0] - preds[1] - difference)
            by_model.setdefault(name, {})[outcome] = {
                "aspirin_lmwh_forecast_pct": preds.tolist(),
                "arm_errors_pp": arm_error.tolist(),
                "difference_error_pp": error,
            }
    for rows in by_model.values():
        rows["mean_absolute_errors_pp"] = {
            "arm_risks": float(
                np.mean([np.abs(x["arm_errors_pp"]) for x in rows.values()])
            ),
            "treatment_difference": float(
                np.mean([abs(x["difference_error_pp"]) for x in rows.values()])
            ),
        }
    return by_model


def interval(events, totals, alpha=0.05):
    a, b = events
    n, m = totals
    lo, hi = confint_proportions_2indep(
        a, n, b, m, method="newcomb", compare="diff", alpha=alpha
    )
    return [100 * (a / n - b / m), 100 * float(lo), 100 * float(hi)]


def run():
    external = json.loads((ROOT / "forecasts.json").read_text())
    complement = json.loads((ROOT / "complement_forecasts.json").read_text())
    with (ROOT / "fracture_figures.csv").open() as f:
        rows = list(csv.DictReader(f))
    target = {}
    raw_target = {}
    for row in rows:
        k = row["outcome"]
        target[k] = (
            [float(row[f"{arm}_pct"]) for arm in ("aspirin", "lmwh")],
            float(row["difference_pct"]),
        )
        risks = [
            100 * int(row[f"{arm}_events"]) / n
            for arm, n in (("aspirin", 374), ("lmwh", 357))
        ]
        raw_target[k] = (risks, risks[0] - risks[1])
    neck = json.loads((ROOT / "femoral_neck.json").read_text())
    comparisons = {}
    counts = [neck[arm]["total"] for arm in ("Aspirin", "LMWH")]
    neck_targets = {}
    for endpoint in (
        "any_dvt",
        "major_bleeding",
        "any_bleeding",
        "symptomatic_proximal_dvt",
        "symptomatic_pe",
    ):
        events = [neck[arm][endpoint] for arm in ("Aspirin", "LMWH")]
        rd, lo, hi = interval(events, counts)
        comparisons[endpoint] = {
            "aspirin_minus_lmwh_pp": rd,
            "newcombe_95_pp": [lo, hi],
            "upper_one_sided_95_pp": interval(events, counts, alpha=0.10)[2],
        }
        key = {"any_dvt": "any_dvt", "major_bleeding": "bleeding"}.get(endpoint)
        if key:
            neck_targets[key] = (
                [100 * e / n for e, n in zip(events, counts, strict=True)],
                rd,
            )
    # Under one continuous stream of 1:1:1 balanced blocks of six, only the
    # last incomplete block can change the totals from exact balance.
    observed = tuple(neck[a]["total"] for a in ("Aspirin", "LMWH", "Rivaroxaban"))
    blocks, remainder = divmod(sum(observed), 6)
    feasible = sorted(
        {
            tuple(2 * blocks + b[:remainder].count(i) for i in range(3))
            for b in set(permutations((0, 0, 1, 1, 2, 2)))
        }
    )
    selected = [r for r in rows if r["outcome"] in ("pe", "proximal_dvt")]
    unique_bounds = {}
    for arm, n in (("aspirin", 374), ("lmwh", 357)):
        counts_arm = [int(r[f"{arm}_events"]) for r in selected]
        unique_bounds[arm] = [max(counts_arm), min(sum(counts_arm), n)]
    a, h = unique_bounds["aspirin"], unique_bounds["lmwh"]
    unique_bounds["difference_pp"] = [
        100 * (a[0] / 374 - h[1] / 357),
        100 * (a[1] / 374 - h[0] / 357),
    ]
    return {
        "observed_pe_or_proximal_dvt_marginal_bounds": unique_bounds,
        "external_geriatric": score_forecasts(external, target),
        "other_trauma_to_geriatric": score_forecasts(complement, raw_target),
        "external_neck_descriptive": score_forecasts(external, neck_targets),
        "neck_pairwise": comparisons,
        "neck_reported_block_scheme": {
            "observed": observed,
            "possible_single_stream_totals": feasible,
            "compatible": observed in feasible,
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    d = json.dumps(run(), sort_keys=True, indent=2, allow_nan=False) + "\n"
    dest = ROOT / "results.json"
    if args.write:
        dest.write_text(d)
    else:
        assert dest.read_text() == d
    print(
        "Verified the external and same-trial scores, the femoral-neck intervals and the allocation check."
    )
