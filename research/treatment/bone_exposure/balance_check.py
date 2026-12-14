"""Post hoc overlap-weight check. No optimization or selection on the outcome."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from compare import encoder, ess, standardized
from survey import HERE, get_cohort


def results(cache):
    eligible, _ = get_cohort(cache)
    for comparator in ["LISINOPRIL", "OTHER_ARB"]:
        frame = eligible[
            eligible.arm.isin(["LOSARTAN", comparator]) & eligible.BMD.notna()
        ]
        drug = frame.arm.eq("LOSARTAN").to_numpy(dtype=int)
        y = frame.BMD.to_numpy()
        w = frame.weight.to_numpy()
        # Pooled propensity fit for numerical balance only, no evaluation on these rows.
        # A second fit omits potentially downstream diagnoses and concomitant treatments.
        for spec in ("full", "demographics"):
            enc = encoder()
            x = enc.fit_transform(frame)
            if spec == "demographics":
                names = enc.get_feature_names_out()
                keep = np.array(
                    [
                        n.startswith(
                            (
                                "age",
                                "female",
                                "BMXHT",
                                "education_",
                                "RIDRETH1_",
                                "smoke_",
                                "cycle_",
                            )
                        )
                        for n in names
                    ]
                )
                x = x[:, keep]
            x = StandardScaler().fit_transform(x)
            fit = LogisticRegression(
                penalty=None, solver="lbfgs", tol=1e-10, max_iter=2000
            )
            fit.fit(x, drug, sample_weight=w / w.mean())
            p = fit.predict_proba(x)[:, 1]
            a = w * drug * (1 - p)
            b = w * (1 - drug) * p
            np.testing.assert_allclose(
                np.average(x, axis=0, weights=a),
                np.average(x, axis=0, weights=b),
                rtol=0,
                atol=5e-5,
            )
            diagnostic = pd.DataFrame(standardized(frame, drug, w, p))
            yield {
                "comparator": comparator,
                "covariates": spec,
                "losartan_ess": ess(a),
                "comparator_ess": ess(b),
                "largest_abs_smd_full_panel": diagnostic.overlap_smd.abs().max(),
                "density_difference": np.average(y, weights=a)
                - np.average(y, weights=b),
            }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cache", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    table = pd.DataFrame(results(args.cache))
    destination = HERE / "balance_check.csv"
    if args.write:
        table.to_csv(destination, index=False, float_format="%.9g")
    else:
        pd.testing.assert_frame_equal(
            table, pd.read_csv(destination), rtol=1e-6, atol=1e-7
        )
    print(table.to_string(index=False))
