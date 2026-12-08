"""Locate the generated fracture coordinate and verify the readout at each checkpoint."""

import argparse

import numpy as np
import pandas as pd
from cohort import HERE, table
from forecast import STEPS


def diagnostics(write):
    rows = []
    for fold in range(4):
        for seed in (22, 251):
            with (
                np.load(HERE / "weights" / f"{fold}-primary-{seed}.npz") as a,
                np.load(HERE / "weights" / f"{fold}-challenger-{seed}.npz") as b,
            ):
                assert set(a.files) == set(b.files)
                for key in a:
                    np.testing.assert_array_equal(a[key], b[key])
                for step in STEPS:
                    values = (
                        a[f"draws_{step}"][:, -1].astype(float) * a["sd"][-1]
                        + a["mean"][-1]
                    )
                    rows.append(
                        {
                            "fold": fold,
                            "seed": seed,
                            "step": step,
                            "draws_per_variant": len(values),
                            "min_score": values.min(),
                            "max_score": values.max(),
                            "events_per_variant": sum(values >= 0.5),
                        }
                    )
    table(pd.DataFrame(rows), "draw_diagnostics.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    diagnostics(p.parse_args().write)
