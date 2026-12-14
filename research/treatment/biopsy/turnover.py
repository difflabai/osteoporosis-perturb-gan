"""Calculate within-person turnover changes without joining to biopsy identities."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from datasets_geo import WORKBOOK, verify
from measure import draw_indices
from reference import save

MARKERS = ["CTX", "TRAP5b", "PINP", "OCN"]


def load(folder):
    values = pd.read_excel(folder / WORKBOOK, sheet_name="Fig1b and 1c", header=None)
    expected = ["CTx, ng/mL", "TRAP5b U/L", "P1NP, ug/L", "OCN, ng/mL"]
    for j in (1, 5):
        if [q.strip() for q in values.iloc[1, j : j + 4]] != expected:
            raise ValueError("Unexpected time points")
    z = values.iloc[2:, :13].dropna(subset=[0])
    y = z[0].map({"Denosumab": 1, "Placebo": 0}).to_numpy(dtype=int)
    if np.bincount(y).tolist() != [24, 24]:
        raise ValueError("Unexpected group")
    raw = z.iloc[:, 1:].to_numpy(dtype=float)
    if raw.shape != (48, 12) or not np.isfinite(raw).all():
        raise ValueError("Missing measurements")
    return y, np.split(raw, 3, axis=1)


def evaluate(y, before, after, supplied):
    if before.min() <= 0:
        raise ValueError("Invalid baseline")
    calc = 100 * (after / before - 1)
    check = []
    for j, key in enumerate(MARKERS):
        errors = np.abs(calc[:, j] - supplied[:, j])
        check.append(
            {
                "marker": key,
                "maximum_abs_error_pp": errors.max(),
                "over_0.01_pp": sum(errors > 0.01),
                "over_one_pp": sum(errors > 1),
                "opposite": sum(supplied[:, j] * calc[:, j] < 0),
            }
        )
    indices = draw_indices(y)
    rows = []
    for label, values in (("supplied", supplied), ("computed", calc)):
        down = values[:, 0] < 0
        formation = values[:, 2]
        targets = {name: values[:, j] for j, name in enumerate(MARKERS)}
        for name, u in (
            ("both down", down & (formation < 0)),
            ("CTX down PINP up", down & (formation > 0)),
        ):
            targets[name] = u.astype(float)
        for key, metric in targets.items():
            x = metric[y == 0]
            v = metric[y == 1]
            c, a = indices
            error = metric[a].mean(1) - metric[c].mean(1)
            l, h = np.quantile(error, [0.025, 0.975])
            rows.append(
                {
                    "source": label,
                    "endpoint": key,
                    "placebo": x.mean(),
                    "denosumab": v.mean(),
                    "difference": v.mean() - x.mean(),
                    "low": l,
                    "high": h,
                    "control_count": int(x.sum()) if key not in MARKERS else "",
                    "treatment_count": int(v.sum()) if key not in MARKERS else "",
                }
            )
    return pd.DataFrame(check), pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    verify(a.folder)
    y, values = load(a.folder)
    check, rows = evaluate(y, *values)
    save("turnover_checks.csv", check, a.write)
    save("turnover.csv", rows, a.write)
    print(check.to_string(index=False))
    print(rows.round(3).to_string(index=False))
