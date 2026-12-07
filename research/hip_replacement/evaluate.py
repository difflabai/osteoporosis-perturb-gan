"""Score the Scottish fits and quantify procedure and independence tradeoffs."""

import argparse
import json
import math
from statistics import NormalDist

import numpy as np
from source import ROOT, record


def scores(methods, health):
    n = np.array(health["n"])
    scored = {}
    for method, forecasts in methods.items():
        rows = {}
        for e, pred in forecasts.items():
            p = np.array(pred)
            y = np.array(health["events"][e])
            loss = (y * (1 - p) ** 2 + (n - y) * p**2).sum() / n.sum()
            diff = np.diff(y / n).item()
            rows[e] = {
                "observed": (y / n).tolist(),
                "brier": loss,
                "observed_total_minus_hemi": diff,
                "forecast_total_minus_hemi": np.diff(p).item(),
                "absolute_difference_error": abs(np.diff(p).item() - diff),
            }
        scored[method] = {
            "endpoints": rows,
            "mean_brier": np.mean([r["brier"] for r in rows.values()]),
            "mean_absolute_difference_error": np.mean(
                [r["absolute_difference_error"] for r in rows.values()]
            ),
        }
    return scored


def procedure_tradeoff(h):
    n = np.array(h["n"])
    e = h["events"]
    instability = np.array(e["dislocation"]) - h["instability_untreated_operatively"]
    assert np.array_equal(instability, np.add(e["open"], e["closed"]))
    other = e["procedure"] - instability
    p, q = instability / n, other / n
    weights = {}
    for w in (0.5, 1, 2):
        mean = w * p + q
        # Each person has burden w, 1, or 0 in these mutually exclusive categories.
        se = math.sqrt(np.sum((w * w * p + q - mean**2) / (n - 1)))
        delta = np.diff(mean).item()
        margin = NormalDist().inv_cdf(0.975) * se
        weights[str(w)] = {
            "total_minus_hemi": delta,
            "approx_95": [delta - margin, delta + margin],
        }
    return {
        "operative_instability": instability.tolist(),
        "other_procedure_without_operative_instability": other.tolist(),
        "equal_burden_weight": -np.diff(q).item() / np.diff(p).item(),
        "weights": weights,
    }


def independence(s):
    out = {}
    n = np.array(s["n"])
    for year, counts in s["independent_over_assessed"].items():
        y, measured = np.asarray(counts).T
        d = np.array(s["deaths"][year])
        missing = n - d - measured
        assert np.all(missing >= 0)
        upper = y + missing
        out[year] = {
            "missing_survivors": missing.tolist(),
            "observed_total_minus_hemi": np.diff(y / measured).item(),
            "alive_independent_count_ranges": np.column_stack((y, upper)).tolist(),
            "total_minus_hemi_bounds": [
                y[1] / n[1] - upper[0] / n[0],
                upper[1] / n[1] - y[0] / n[0],
            ],
        }
    return out


def calibration():
    # Exploratory after learning the target results. Estimate thresholds from Scotland only.
    s = json.loads((ROOT / "scottish.json").read_text())
    probs = {e: [] for e in s["counts"]}
    diagnostics = []
    for seed in (22, 251):
        with np.load(ROOT / f"weights/4-primary-{seed}.npz", allow_pickle=False) as w:
            x = w["draws"][:, :, 0].reshape(3, 2, 4096)
        for (name, y), values in zip(s["counts"].items(), x, strict=True):
            # Fractionally include a tied boundary value so the pooled training
            # prevalence in the fourfold outcome-enriched sample is matched exactly.
            arm_y = np.array(y)
            arm_n = np.array(s["n"]) + 3 * arm_y
            target = 4 * arm_y.sum() / arm_n.sum()
            unique = np.unique(values)
            freq = np.zeros(len(unique))
            for row, arm_weight in zip(values, arm_n / arm_n.sum(), strict=True):
                freq += (
                    arm_weight
                    * np.bincount(np.searchsorted(unique, row), minlength=len(unique))
                    / len(row)
                )
            i = np.searchsorted(freq.cumsum(), 1 - target)
            t = unique[i]
            weight = np.clip((target - freq[i + 1 :].sum()) / freq[i], 0.0, 1.0)
            sampled = (values > t).mean(axis=1) + weight * (values == t).mean(axis=1)
            assert np.isclose(np.average(sampled, weights=arm_n), target)
            probs[name].append(sampled / (4 - 3 * sampled))
            diagnostics.append(
                {
                    "seed": seed,
                    "endpoint": name,
                    "threshold": float(t),
                    "tie_weight": weight,
                    "different_hard_draws_at_zero": int(
                        ((values[0] > 0) != (values[1] > 0)).sum()
                    ),
                }
            )
    return {e: np.mean(v, axis=0).tolist() for e, v in probs.items()}, diagnostics


def calculate():
    trials = json.loads((ROOT / "trial_counts.json").read_text())
    methods = json.loads((ROOT / "forecasts.json").read_text())
    exploratory, check = calibration()
    s = scores(methods, trials["health"])
    main = s["primary_x4"]
    passed = all(
        main[m] < s[base][m]
        for m in ("mean_brier", "mean_absolute_difference_error")
        for base in ("source_arm", "source_pooled")
    )
    return {
        "health": s,
        "advance": passed,
        "clinical_procedure_tradeoff": procedure_tradeoff(trials["health"]),
        "hope_alive_and_independent": independence(trials["hope"]),
        "exploratory_hope_transfer": scores(
            {**methods, "calibrated": exploratory}, trials["hope"]
        ),
        "exploratory_source_thresholds": {
            "forecasts": exploratory,
            "thresholds": check,
            "scores": scores({"calibrated": exploratory}, trials["health"])[
                "calibrated"
            ],
        },
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    record("results.json", calculate(), p.parse_args().write)
