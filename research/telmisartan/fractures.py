"""Bound unique participants with a serious hip or femoral-neck fracture code."""

import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TERMS = ["Hip fracture", "Femoral neck fracture"]


def bounds(frame, prefixes, arm):
    low, high, size = 0, 0, 0
    for prefix in prefixes:
        key = prefix + "_" + arm
        (n,) = frame[key + "_n"].unique()
        low += int(frame[key].max())
        high += min(int(n), int(frame[key].sum()))
        size += int(n)
    return low, high, size


def main():
    result = []
    for comparison, file, prefixes in [
        ("ONTARGET vs ramipril", "source", ["ont"]),
        ("TRANSCEND vs placebo", "source", ["tra"]),
        ("PRoFESS vs placebo", "external", ["asp", "clop"]),
    ]:
        f = pd.read_csv(ROOT / (file + ".csv")).set_index("term").loc[TERMS]
        a, b, na = bounds(f, prefixes, "active")
        c, d, nc = bounds(f, prefixes, "control")
        result.append(
            dict(
                comparison=comparison,
                active_min=a,
                active_max=b,
                active_n=na,
                control_min=c,
                control_max=d,
                control_n=nc,
                min_difference_per_1000=1000 * (a / na - d / nc),
                max_difference_per_1000=1000 * (b / na - c / nc),
            )
        )
    pd.DataFrame(result).to_csv(
        ROOT / "hip_bounds.csv", index=False, float_format="%.10g"
    )


if __name__ == "__main__":
    main()
