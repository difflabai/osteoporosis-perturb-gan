"""Enumerate possible 12-month vertebral-fracture counts in the revised ICU design."""

import argparse
import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "risk_readout"))
from calibrate import read, table


def binomial(n, p):
    return [math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]


def fisher_benefit_tables(n):
    """Equal-sized arms give symmetric conditional tails for the two-sided Fisher test."""
    tables = set()
    for total in range(2 * n + 1):
        mass = 0
        denom = math.comb(2 * n, total)
        for treated in range(max(0, total - n), (total + 1) // 2):
            placebo = total - treated
            mass += math.comb(n, treated) * math.comb(n, placebo)
            if 40 * mass > denom:  # two tails, each at most 0.025
                break
            tables.add((treated, placebo))
    return tables


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    trial = json.loads((ROOT / "design.json").read_text())
    forecasts = {
        r["method"]: float(r["estimate"])
        for r in read(ROOT.parent / "prospective/forecasts.csv")
    }
    primary = forecasts["primary"]
    simple = [v for k, v in forecasts.items() if k not in ("primary", "challenger")]
    baseline = trial["horizon_events"] / trial["horizon_evaluable"]
    # The Australian registry gives the final total but no counts per arm.
    final_n = trial["final_total"] // 3
    final_pilot_n = round(
        final_n * trial["pilot_paired_scans"] / trial["pilot_randomized"]
    )
    revised_n = trial["revised_total"] // 3
    pilot_n = round(revised_n * trial["pilot_paired_scans"] / trial["pilot_randomized"])
    rows = []
    for design, n in [
        ("final total; balanced arms; all observed", final_n),
        ("final total; balanced arms; pilot scan fraction", final_pilot_n),
        ("revised; all observed", revised_n),
        ("revised; pilot scan fraction", pilot_n),
        ("registry; all observed", trial["registry_total"] // 3),
    ]:
        critical = fisher_benefit_tables(n)
        for risk in (baseline, 2 * baseline):
            control_mass = binomial(n, risk)
            for truth in ("HORIZON-PFT year 1", "primary", "null"):
                true_ratio = forecasts[truth]
                treated_mass = binomial(n, risk * true_ratio)
                win = detect = 0.0
                for a, p_active in enumerate(treated_mass):
                    for c, p_control in enumerate(control_mass):
                        joint = p_active * p_control
                        if (a, c) in critical:
                            detect += joint
                        if c and all(
                            abs(a / c - primary) < abs(a / c - v) for v in simple
                        ):
                            win += joint
                rows.append(
                    [
                        design,
                        n,
                        truth,
                        *[
                            f"{x:.9f}"
                            for x in (
                                risk,
                                true_ratio,
                                risk * n,
                                risk * true_ratio * n,
                                control_mass[0],
                                win,
                                detect,
                            )
                        ],
                    ]
                )
    size_rows = []
    for risk in (baseline, 2 * baseline):
        for method in ("HORIZON-PFT year 1", "primary"):
            active = risk * forecasts[method]
            mid = (risk + active) / 2
            # Equal arms, two-sided alpha 0.05, 80% power; normal approximation.
            null_sd = math.sqrt(2 * mid * (1 - mid))
            alternative_sd = math.sqrt(risk * (1 - risk) + active * (1 - active))
            n = math.ceil(
                (
                    (
                        NormalDist().inv_cdf(0.975) * null_sd
                        + NormalDist().inv_cdf(0.8) * alternative_sd
                    )
                    / (risk - active)
                )
                ** 2
            )
            size_rows.append([method, f"{risk:.9f}", f"{active:.9f}", n])
    table(
        ROOT / "planning_size.csv",
        [
            "assumed_effect",
            "assumed_control_risk",
            "assumed_active_risk",
            "approximate_evaluable_per_arm_80_percent",
        ],
        size_rows,
        args.write,
    )
    table(
        ROOT / "operating_characteristics.csv",
        [
            "design",
            "evaluable_per_arm",
            "assumed_effect",
            "assumed_control_risk",
            "assumed_risk_ratio",
            "expected_control_events",
            "expected_active_events",
            "unscorable_zero_control_probability",
            "primary_closest_probability",
            "two_sided_fisher_benefit_probability",
        ],
        rows,
        args.write,
    )


if __name__ == "__main__":
    main()
