"""Check baseline FAC support across two independent post-fracture cohorts."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from prepare import DESIGN, fetch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "baseline_prognosis"))
from trial import source_path


def project():
    source = pd.read_excel(source_path(), usecols=["FAC B", "FAC I"]).dropna()
    target_path = fetch(DESIGN["target"])
    idx = "Participant code"
    target = pd.read_excel(target_path, usecols=[idx, "Intervention", "FAC_T0"]).dropna(
        subset=[idx]
    )
    target = target.set_index(idx, verify_integrity=True).rename(
        columns={"Intervention": "arm"}
    )
    target = target.loc[target.arm.isin([DESIGN["active"], DESIGN["control"]])].copy()
    before, response = source["FAC B"], source["FAC I"].ge(4)
    in_common = sorted(set(before) & set(target.FAC_T0.dropna()))
    clipped = target.FAC_T0.dropna().clip(before.min(), before.max())
    if len(in_common) != 1 or set(clipped) != set(in_common):
        raise ValueError("Baseline support has changed. Reassess the transport design.")
    boundary = in_common[0]
    scores = pd.DataFrame(index=target.index)
    scores["source_prevalence"] = response.mean()
    scores["source_boundary"] = response[before.eq(boundary)].mean()
    rows = []
    for arm, group in target.groupby("arm"):
        for level in sorted(set(before) | set(group.FAC_T0.dropna())):
            mask = before.eq(level)
            rows.append(
                dict(
                    arm=arm,
                    baseline_fac=level,
                    source_n=int(mask.sum()),
                    source_responded=int(response[mask].sum()),
                    target_n=int(group.FAC_T0.eq(level).sum()),
                    target_baseline_missing=group.FAC_T0.isna().sum(),
                )
            )
    outcomes = pd.read_excel(target_path, usecols=[idx, "FAC_T2"]).dropna(subset=[idx])
    followup = outcomes.set_index(idx, verify_integrity=True).loc[
        target.index, "FAC_T2"
    ]
    target["response"] = followup.ge(4).where(followup.notna(), np.nan).astype(float)
    return target, scores, pd.DataFrame(rows)
