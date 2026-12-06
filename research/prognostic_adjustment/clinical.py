"""Check how the measured primary outcome relates to the treatment decision."""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "functional_transport"))
from prepare import fetch

PLAN = json.loads((ROOT / "design.json").read_text())
STUDY = json.loads((ROOT.parent / "functional_transport/design.json").read_text())[
    PLAN["source"]
]


def clinical(path):
    d = pd.read_excel(path, header=25)
    out = []
    for code, g in d.groupby("Group"):
        a0, a1 = g["Max MVT F baseline (N)"], g["Max MVT F Follow-up (N)"]
        c0, c1 = g["Max MVT NF baseline (N)"], g["Max MVT NF Follow-up (N)"]
        valid = a0.notna() & a1.notna() & c0.gt(0) & c1.gt(0)
        pre, post = 100 * a0[valid] / c0[valid], 100 * a1[valid] / c1[valid]
        change = post - pre
        crossed = change.ge(10)
        # The trial flagged one baseline ratio above 150% after a motor block.
        sensitivity = change.loc[pre.le(150)]
        out.append(
            dict(
                arm=PLAN["active"] if code == 2 else PLAN["control"],
                paired=len(change),
                fractured_force_change_N=(a1 - a0)[valid].mean(),
                contralateral_force_change_N=(c1 - c0)[valid].mean(),
                ratio_change_pp=change.mean(),
                gained_10_ratio_points=int(crossed.sum()),
                ratio_gain_without_fractured_force_gain=int(
                    (crossed & (a1 - a0)[valid].le(0)).sum()
                ),
                baseline_ratio_above_150=int(pre.gt(150).sum()),
                ratio_change_without_high_baseline=sensitivity.mean(),
                independent_by_day7=int(g["Day of independent mobility"].le(7).sum()),
            )
        )
    return out


def main():
    rows = clinical(fetch(STUDY))
    pd.DataFrame(rows).to_csv(ROOT / "clinical.csv", index=False, float_format="%.9f")
    scenario = json.loads((ROOT / "reference_design.json").read_text())
    from sizing import normal_count, t_count

    rows = []
    for target in sorted({PLAN["planning_effect"], scenario["effect"]}):
        variance = 2 * scenario["sd"] ** 2
        n = normal_count(variance, target)
        rows.append(
            dict(
                reference=scenario["study"],
                sd=scenario["sd"],
                effect=target,
                analyzable_per_arm=int(np.ceil(n)),
                t_per_arm=t_count(variance, target),
            )
        )
    pd.DataFrame(rows).to_csv(ROOT / "reference_planning.csv", index=False)


if __name__ == "__main__":
    main()
