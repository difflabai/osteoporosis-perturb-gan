"""Transfer archived shoulder-surgery forecasts and bound missing outcomes."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parent
STEPS = (750, 1500, 3000)
VARIANTS = ("primary", "challenger")
ARMS = ("plate", "nonoperative")


def source_data(source):
    path = ROOT / "sources" / f"{source}.json"
    rows = json.loads(path.read_text())["groups"]
    truth = {r["arm"]: (r["events"], r["total"]) for r in rows}
    progress = {s: {} for s in STEPS}
    for variant in VARIANTS:
        by_step = {s: [] for s in STEPS}
        for seed in (22, 251):
            with np.load(
                ROOT / "weights" / source / f"{variant}-{seed}.npz", allow_pickle=False
            ) as w:
                assert (
                    w["source_sha256"].item()
                    == hashlib.sha256(path.read_bytes()).hexdigest()
                )
                draws = w["draws"]
                assert draws.shape == (len(rows), 4096, 1) and np.isfinite(draws).all()
                for s in STEPS:
                    risk = (
                        (draws > 0).mean(axis=(1, 2)) if s == 3000 else w[f"risk_{s}"]
                    )
                    by_step[s].append(risk)
        for s in STEPS:
            progress[s][variant] = dict(
                zip(truth, np.mean(by_step[s], axis=0), strict=True)
            )
    return truth, progress


def difference(table):
    y, n = table.T
    p = y / n
    z = norm.ppf(0.975)
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    delta = p[0] - p[1]
    return [
        delta,
        delta - np.hypot(p[0] - (c - h)[0], (c + h)[1] - p[1]),
        delta + np.hypot((c + h)[0] - p[0], p[1] - (c - h)[1]),
    ]


def compare(training, target, arms):
    truth, progress = training
    observed = np.array([target[a] for a in arms])
    y, n = np.array([truth[a] for a in arms]).T
    ref = {
        "raw": y / n,
        "jeffreys": (y + 0.5) / (n + 1),
        "pooled": np.repeat(y.sum() / n.sum(), 2),
    }
    ty, tn = observed.T
    contrast = difference(observed)
    output = {}
    for step, models in progress.items():
        methods = {k: np.array([v[a] for a in arms]) for k, v in models.items()} | ref
        output[step] = {}
        for k, p in methods.items():
            loss = (ty * (1 - p) ** 2 + (tn - ty) * p**2).sum() / tn.sum()
            output[step][k] = {
                "risks": p.tolist(),
                "risk_difference": p[0] - p[1],
                "brier": loss,
            }
    last = output[3000]
    gain = min(
        v["brier"] - last["primary"]["brier"] for k, v in last.items() if k != "primary"
    )
    error = abs(last["primary"]["risk_difference"] - contrast[0])
    return {
        "arms": list(arms),
        "observed_events_and_totals": observed.tolist(),
        "observed_difference": contrast,
        "checkpoints": output,
        "gain_over_best": gain,
        "absolute_contrast_error": error,
        "passes_primary_thresholds": bool(gain >= 0.005 and error <= 0.05),
    }


def missing_bounds(truth, randomized):
    extras = {k: randomized[k] - n for k, (_, n) in truth.items()}
    out = {}
    for a, b in [
        ARMS,
        ("hemiarthroplasty", "nonoperative"),
        ("plate", "hemiarthroplasty"),
    ]:
        risks = [
            (truth[a][0] + i) / randomized[a] - (truth[b][0] + j) / randomized[b]
            for i in range(extras[a] + 1)
            for j in range(extras[b] + 1)
        ]
        # Give every extra event to the lower-risk group first, holding the higher arm fixed.
        needed = int(np.ceil(truth[a][0] * randomized[b] / randomized[a])) - truth[b][0]
        out[f"{a}_minus_{b}"] = {
            "min": min(risks),
            "max": max(risks),
            "extra_comparator_events_to_erase_excess": needed,
            "unreported_comparator_outcomes": extras[b],
        }
    return out


def activity_bounds(data):
    # Order statistics from rounded summaries. Each cut point is well clear of its rounding interval.
    assert data["dibben_min"] - 0.05 > 30 and data["sanders_q3"] + 0.05 < 30
    assert data["dash_median"] + 0.05 < 16
    n = data["arm_n"]
    # R type-7 quartile, allowing the interpolated 75th percentile to lie between ordered values.
    at_least_low_strict = int(np.floor(1 + 0.75 * (n - 1)))
    at_least_low_disability = data["dash_n"] // 2
    overlap = max(
        0, at_least_low_disability + at_least_low_strict - data["participants"]
    )
    return {
        "threshold_minutes": 30,
        "loose_below": 0,
        "strict_below_at_least": at_least_low_strict,
        "dash_at_most_16_at_least": at_least_low_disability,
        "low_disability_and_below_strict_at_least": overlap,
    }


def run():
    data = json.loads((ROOT / "observations.json").read_text())
    two = source_data("two")
    complex_fit = source_data("complex")
    sw = data["swedish_plate"]
    result = {
        "two_to_complex": compare(two, complex_fit[0], ARMS),
        "complex_to_two": compare(complex_fit, two[0], ARMS),
    }
    for name, cutoff in [("reported", float("inf")), ("24m", 24.0)]:
        target = {
            a: (
                sum(r[0] == a and r[1] <= cutoff for r in sw["revisions"]),
                sw["included"][a],
            )
            for a in ARMS
        }
        for label, model in [("two", two), ("complex", complex_fit)]:
            result[f"{label}_to_sweden_{name}"] = compare(model, target, ARMS)
    hemi = data["swedish_hemi"]
    target = {
        a: (len(times), hemi["included"][a])
        for a, times in hemi["revision_months"].items()
    }
    result["complex_to_sweden_hemi"] = compare(
        complex_fit, target, ("hemiarthroplasty", "nonoperative")
    )
    plates = [r for r in sw["revisions"] if r[0] == "plate"]
    good = [r for r in plates if abs(r[2] - 135) <= 20 and abs(r[3]) <= 25]
    strict = [r for r in plates if abs(r[2] - 135) < 20 and abs(r[3]) < 25]
    return {
        "transfers": result,
        "randomized_difference_bounds": missing_bounds(
            complex_fit[0], data["complex_randomized"]
        ),
        "revision_audit": {
            "after_12_months": sum(r[1] > 12 for r in plates),
            "strictly_after_24_months": sum(r[1] > 24 for r in plates),
            "within_reduction_angles": len(good),
            "strictly_within_angles": len(strict),
            "revised_with_good_angles_after_12_months": sum(r[1] > 12 for r in good),
        },
        "movement": activity_bounds(data["accelerometry"]),
    }


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--write", action="store_true")
    path = ROOT / "results.json"
    text = json.dumps(run(), indent=2, allow_nan=False) + "\n"
    if args.parse_args().write:
        path.write_text(text)
    elif path.read_text() != text:
        raise ValueError("Recalculated results differ")
