"""Count extra appointments needed to preserve existing offers and include missing walks."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from access_rules import RULES
from cohort_data import CUT, HERE, store, us
from infer import allocate


def workload(cache, write):
    d = us(cache, 2, True)
    f = pd.read_csv(HERE / "access_forecasts.csv").set_index("id").loc[d.index]
    base = allocate(f.requires_walk, 130)
    missing = ~d.available.to_numpy()
    assert not base[missing].any()
    rows = []
    for method in RULES:
        if method == "requires_walk":
            continue
        extra = allocate(f[method], 130) * missing
        for group, g in [
            ("all_extra", np.ones(len(d), bool)),
            ("missing_walk", ~d.gait_measured.to_numpy()),
        ]:
            w = extra * g
            rows.append(
                {
                    "method": method,
                    "subset": group,
                    "existing_appointments": base.sum(),
                    "extra_appointments": w.sum(),
                    "extra_low": w @ (d.density <= CUT),
                    "extra_unknown": w @ d.density.isna(),
                    "extra_above_cutoff": w @ (d.density > CUT),
                }
            )
    store(pd.DataFrame(rows), "followup_capacity.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    workload(a.cache, a.write)
