"""Post hoc, verify additional hip and lumbar density findings in the lower-risk group."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from inputs import HERE, LEVELS, module, release, save


def audit(cache, write):
    cases = pd.read_csv(HERE / "confirmed_findings.csv").set_index("SEQN")
    ids = cases.index[(cases.neck > 0.577) & (cases.hip < 3) & (cases.major < 20)]
    hip = module(cache, "DXXFEM_H").reindex(ids)
    spine = release(cache, "DXXSPN_H").reindex(ids)
    vertebrae = release(cache, "DXXVFA_H").reindex(ids)
    d = cases.loc[ids, ["neck", "hip", "major", "updated_hip", "updated_major"]].copy()
    d["total_hip"] = hip.DXXOFBMD.where(hip.DXXFMBCC.round().eq(0))
    d["lumbar"] = spine.DXXOSBMD.where(
        spine.DXXOSBCC.round().eq(0) & spine.DXASPNST.eq(1)
    )
    lumbar_levels = [level for level in LEVELS if level.startswith("L")]
    d["valid_lumbar_density_levels"] = sum(
        spine[f"DXX{level}BCC"].round().eq(0) & spine[f"DXX{level}BMD"].notna()
        for level in lumbar_levels
    )
    d["confirmed_lumbar_deformity"] = np.any(
        [
            vertebrae["DXX" + k + "CC"].round().eq(0)
            & vertebrae["DXX" + k + "FX"].round().ge(2)
            for k in lumbar_levels
        ],
        axis=0,
    )
    for tag, ht, lt in [
        ("hologic", 0.637, 0.772),
        ("updated", 0.963 - 2.5 * 0.119, 1.065 - 2.5 * 0.122),
    ]:
        d[tag] = np.select(
            [
                d.total_hip.le(ht) | d.lumbar.le(lt),
                d.total_hip.gt(ht) & d.lumbar.gt(lt),
            ],
            ["low_at_other_site", "both_other_sites_above"],
            default="other_site_unresolved",
        )
    save(d.reset_index(), "other_sites.csv", write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    audit(a.cache, a.write)
