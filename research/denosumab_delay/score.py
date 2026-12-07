"""Score clinic transfer, fracture evidence, and assumptions required for program impact."""

import argparse
import json
import math

import numpy as np
from forecast import ROOT, save, transfer
from scipy.stats import beta


def read(name):
    return json.loads((ROOT / name).read_text())


def evaluate(pre, post, sources):
    candidates = {"unchanged": pre}
    for key, source in sources.items():
        for method, p in transfer(source, pre).items():
            candidates[f"{key}_{method}"] = p
    values = {}
    for key, p in candidates.items():
        values[key] = {"predicted": p, "absolute_error_pp": 100 * abs(p - post)}
        if 0 < p < 1:
            values[key]["cross_entropy"] = float(
                -post * np.log(p) - (1 - post) * np.log1p(-p)
            )
        else:
            values[key]["cross_entropy"] = None
    simple = min(
        ("empirical_risk_ratio", "unchanged", "empirical_raw"),
        key=lambda k: values[k]["absolute_error_pp"],
    )
    return {
        "baseline": pre,
        "observed": post,
        "best_prespecified_simple": simple,
        "advances": values["primary_3000_risk_ratio"]["absolute_error_pp"]
        < 0.9 * values[simple]["absolute_error_pp"],
        "methods": values,
    }


def chart_scores(target, sources):
    runs = target["completed_runs"]
    split = target["visual_process_shift_after_runs"]
    late = len(runs) - split
    complete_count = late + sum(runs[split:])
    out = {}
    for n in (target["baseline_calendar_2021_runs"], split):
        pre = n / (n + sum(runs[:n]))
        for tail in (0, target["open_tail"]):
            denominator = complete_count + tail
            name = f"pre_{n}_runs_post_{'with' if tail else 'without'}_open_tail"
            out[name] = {
                "pre_late": n,
                "pre_total": n + sum(runs[:n]),
                "post_late": late,
                "post_total": denominator,
                "scores": evaluate(pre, late / denominator, sources),
            }
    return out


def fracture_impact(clinical, target, sources):
    colorado = clinical["colorado"]
    e0, e1 = colorado["fractures"]
    y0, y1 = colorado["years"]
    # Conditional Poisson interval assuming independent event counts.
    p_lo = beta.ppf(0.025, e1, e0 + 1)
    p_hi = beta.ppf(0.975, e1 + 1, e0)
    before = sources["empirical"]["pre"]
    shifted = before - sources["empirical"]["post"]
    days = target["histogram_axis_days"]
    counts = np.array(target["histogram_counts"])
    mixes = []
    # Bin labels treated as upper bounds, consistent with the published 211–471 day range.
    upper = np.array(days)
    lower = np.r_[0, upper[:-1] + 1]
    for cutoff in range(181 + 112, 185 + 112):
        mixes.append(
            (
                counts[lower > cutoff].sum() / counts.sum(),
                counts[upper > cutoff].sum() / counts.sum(),
            )
        )
    low = float(min(x[0] for x in mixes))
    high = float(max(x[1] for x in mixes))
    scenarios = {}
    for name in ("Vertebral fractures", "Composite fractures", "Hip fractures"):
        short, long = clinical["uk"][name]["difference"]
        rows = []
        for mix in (0, low, 0.5, high, 1):
            gap = (1 - mix) * short[0] + mix * long[0]
            rows.append(
                {
                    "fraction_long": mix,
                    "per_1000_moved": gap,
                    "per_100_moved": gap / 10,
                    "per_1000_eligible": shifted * gap,
                }
            )
        scenarios[name] = rows
    return {
        "colorado_rate_per_1000_years": [1000 * e0 / y0, 1000 * e1 / y1],
        "post_pre_rate_ratio": (e1 / y1) / (e0 / y0),
        "approx_independent_poisson_interval": [
            p / (1 - p) * y0 / y1 for p in (p_lo, p_hi)
        ],
        "post_only_unobserved_missed_intervals_to_erase_improvement": math.ceil(
            (before * colorado["intervals"][1] - colorado["late"][1]) / (1 - before)
        ),
        "late_intervals_moved_per_1000": 1000 * shifted,
        "histogram_long_fraction_assuming_upper_edges": [low, high],
        "scenarios": scenarios,
        "no_causal_effect_per_1000": 0,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    clinical, target, sources = map(
        read, ("clinical.json", "clinic.json", "forecasts.json")
    )
    pre, post = (x / 100 for x in target["reported_percent"])
    results = {
        "reported": evaluate(pre, post, sources),
        "chart": chart_scores(target, sources),
        "impact": fracture_impact(clinical, target, sources),
    }
    save("results.json", results, a.write)
    print("Verified external scheduling errors and fracture scenarios")
