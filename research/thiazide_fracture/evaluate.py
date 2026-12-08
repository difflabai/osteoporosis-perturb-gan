"""Compare locked late predictions with ALLHAT Fig 2 and reproduce observed contrasts."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
from curves import ARMS, ROOT, at, csv_string, paths, pdf, trace

# Printed unadjusted cumulative rates in the ALLHAT main table, per 1000.
TABLE = np.array([[1.9, 2.3], [4.7, 5.1], [6.8, 8.7], [10.2, 11.8], [13.3, 16.5]])
AT_RISK = {
    "randomized": [
        [10156, 9922, 9609, 9222, 8208, 5053],
        [11993, 11701, 11317, 10861, 9678, 5941],
    ],
    "extended": [
        [7613, 7429, 7192, 6904, 6521, 5990, 5434, 4889, 4401, 3692],
        [8978, 8745, 8450, 8109, 7693, 7045, 6391, 5777, 5170, 4330],
    ],
}


def area(curve, h):
    x, y = curve
    keep = (x > 0) & (x < h)
    return np.trapz(np.r_[0, y[keep], at(curve, h)], np.r_[0, x[keep], h])


def observations(data):
    lines = paths(data)
    output = []
    for cohort, stop in [("randomized", 5), ("extended", 9)]:
        curves = [trace(lines[cohort, arm], cohort) for arm in ARMS]
        for h in np.arange(0, stop + 0.01, 0.25):
            risks = np.array([at(c, h) for c in curves])
            # Evaluate the effect of reading 0.01 year either side, separately by arm.
            near = np.array(
                [[at(c, max(0, h - 0.01)), at(c, min(stop, h + 0.01))] for c in curves]
            )
            delta = (risks[1] - risks[0]) * 1000
            shift = (
                max(
                    abs(near[1, 1] - near[0, 0] - delta / 1000),
                    abs(near[1, 0] - near[0, 1] - delta / 1000),
                )
                * 1000
            )
            rmst = (area(curves[1], h) - area(curves[0], h)) * 365.25
            output.append(
                dict(
                    cohort=cohort,
                    year=h,
                    **dict(zip(ARMS, risks, strict=True)),
                    prevented_per_1000=delta,
                    rmst_gain_days=rmst,
                    x_shift_max_change_per_1000=shift,
                    **{
                        f"at_risk_{a}": AT_RISK[cohort][i][int(h)]
                        if h.is_integer()
                        else ""
                        for i, a in enumerate(ARMS)
                    },
                )
            )
    return output


def score(observed):
    actual = {
        r["year"]: np.array([r[a] for a in ARMS]) * 1000
        for r in observed
        if r["cohort"] == "randomized"
    }
    from_table = np.array([actual[y] for y in range(1, 6)]) - TABLE
    assert abs(from_table).max() < 0.20
    checks = [
        {
            "year": y,
            "arm": arm,
            "figure_per_1000": actual[y][i],
            "printed_per_1000": TABLE[y - 1, i],
            "figure_minus_table": from_table[y - 1, i],
        }
        for y in range(1, 6)
        for i, arm in enumerate(ARMS)
    ]
    output = []
    for period in ("development", "late"):
        with (ROOT / f"{period}_forecasts.csv").open() as f:
            panel = list(csv.DictReader(f))
        groups = defaultdict(list)
        for r in panel:
            y = float(r["year"])
            forecast = np.array([float(r[a]) for a in ARMS]) * 1000
            groups[r["method"], r["step"], r["draw_repeat"], r["seed"]].append(
                (y, forecast)
            )
        for (method, step, repeat, seed), predictions in groups.items():
            for targets in ["figure", "table"] if period == "late" else ["figure"]:
                errors = np.array(
                    [
                        values
                        - (actual[y] if targets == "figure" else TABLE[int(y) - 1])
                        for y, values in predictions
                    ]
                )
                output.append(
                    {
                        "period": period,
                        "target": targets,
                        "method": method,
                        "step": step,
                        "draw_repeat": repeat,
                        "seed": seed,
                        "arm_mae_per_1000": abs(errors).mean(),
                        "difference_mae_per_1000": abs(
                            errors[:, 1] - errors[:, 0]
                        ).mean(),
                    }
                )
    return output, checks


def crude_effect(study, outcome, active, na, control, nc):
    # Newcombe hybrid Wilson-score interval for independent binomial proportions.
    z = 1.959963984540054

    def wilson(x, n):
        p = x / n
        centre = (p + z * z / (2 * n)) / (1 + z * z / n)
        half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        return p, centre - half, centre + half

    a, al, au = wilson(active, na)
    c, cl, cu = wilson(control, nc)
    diff = a - c
    lo = diff - np.hypot(a - al, cu - c)
    hi = diff + np.hypot(au - a, c - cl)
    return {
        "study": study,
        "outcome": outcome,
        "active_events": active,
        "active_total": na,
        "control_events": control,
        "control_total": nc,
        "active_minus_control_per_1000": diff * 1000,
        "lo_per_1000": lo * 1000,
        "hi_per_1000": hi * 1000,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pdf", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    obs = observations(pdf(args.pdf))
    scores, checks = score(obs)
    counts = [
        crude_effect("HYVET", "first_validated_fracture", 38, 1933, 52, 1912),
        crude_effect("DCP", "hypokalemia", 406, 6756, 298, 6767),
        crude_effect(
            "LaCroix HCTZ 12.5 mg", "clinical_or_vertebral_fracture", 11, 108, 9, 105
        ),
        crude_effect(
            "LaCroix HCTZ 25 mg", "clinical_or_vertebral_fracture", 12, 107, 9, 105
        ),
    ]
    for name, rows in [
        ("curve_outcomes", obs),
        ("forecast_errors", scores),
        ("table_check", checks),
        ("clinical_counts", counts),
    ]:
        path = ROOT / f"{name}.csv"
        data = csv_string(rows)
        if args.write:
            path.write_text(data)
        else:
            assert path.read_text() == data
    print(
        "Verified randomized and extended curve estimates, published rates, forecast scores and observed count contrasts."
    )


if __name__ == "__main__":
    main()
