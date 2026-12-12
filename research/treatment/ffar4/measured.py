"""Keep mature erosion, cell abundance, nuclei and receptor dependence distinct."""

import argparse
import hashlib
import itertools as it
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, ttest_rel

from estimate import holm
from freeze import record, source


def paired(x, y, label, endpoint):
    a, b = np.array(x, dtype=float), np.array(y, dtype=float)
    assert a.ndim == 1 and a.shape == b.shape
    both = np.isfinite(a) & np.isfinite(b)
    a, b = a[both], b[both]
    n = len(a)
    assert 3 <= n <= 10
    d = a - b
    s = np.array(list(it.product([-1, 1], repeat=n)))
    p = (abs(s @ d / n) >= abs(d.mean()) - 1e-11).mean()
    rng = np.random.default_rng(
        int(hashlib.sha256((label + endpoint).encode()).hexdigest()[:12], 16)
    )
    idx = rng.integers(n, size=(10000, n))
    lo, hi = np.percentile(d[idx].mean(axis=1), [2.5, 97.5])
    r = {
        "assay": endpoint,
        "comparison": label,
        "pairs": n,
        "lower_second": int(sum(d > 0)),
        "first": a.mean(),
        "second": b.mean(),
        "mean_reduction": d.mean(),
        "lo": lo,
        "hi": hi,
        "p": p,
        "paired_t_p": ttest_rel(a, b).pvalue,
        "omit_min": ((d.sum() - d) / (n - 1)).min(),
        "omit_max": ((d.sum() - d) / (n - 1)).max(),
    }
    if np.all(a > 0) and endpoint != "attenuation":
        f = d / a
        low, high = np.percentile(f[idx].mean(axis=1), [2.5, 97.5])
        r.update(
            mean_fraction=f.mean(),
            median_fraction=np.median(f),
            fraction_lower=low,
            fraction_upper=high,
            fraction_at_least_30=int((f >= 0.3).sum()),
        )
    return r


def treated(folder):
    tug = source(folder, "FFAR4_Signaling_Resorption.txt")
    octo = source(folder, "SSTR2_Signaling_Resorption.txt")
    c5 = source(folder, "C5AR1.txt")
    for f in (tug, octo, c5):
        assert 0 < f.filter(regex="^Res_").count().min() <= len(f)
    s = "somatostatin-14"
    o = "octreotide"
    t = "TUG-891"
    c = "C5a agonist"
    primary = [
        paired(frame[a], frame[b], label, "erosion")
        for frame, a, b, label in [
            (tug, "Res_Veh", "Res_TUG891_1nM", t),
            (octo, "Res_Veh", "Res_OCT_10nM", o),
            (octo, "Res_Veh", "Res_SST_100nM", s),
            (c5, "Res_MSO", "Res_Agonist", c),
        ]
    ]
    for r, p in zip(primary, holm([q["p"] for q in primary]), strict=True):
        r["holm"] = p
    check = [
        paired(
            octo.Res_OCT_10nM_Anta_100nM,
            octo.Res_OCT_10nM,
            "octreotide plus antagonist vs octreotide",
            "antagonism",
        ),
        paired(
            octo.Res_Veh,
            octo.Res_OCT_10nM_Anta_100nM,
            "vehicle vs octreotide plus antagonist",
            "antagonism",
        ),
        paired(
            c5["Res_Ago+Antago"],
            c5.Res_Agonist,
            "C5a agonist plus antagonist vs agonist",
            "antagonism",
        ),
    ]
    ffar = source(folder, "FFAR4_Diff.txt")
    sstr = source(folder, "SSTR2_Diff.txt")
    same = []
    for prefix, assay in [("Number_", "cell_number"), ("NucOc_", "nuclei_per_cell")]:
        for frame, ref, drug, label in [
            (ffar, "Veh", "TUG_1nM", t),
            (sstr, "Veh", "OCT_10nM", o),
            (sstr, "Veh", "SST_100nM", s),
            (c5, "DMSO", "Agonist", c),
        ]:
            check.append(
                paired(frame[prefix + ref], frame[prefix + drug], label, assay)
            )
        q = prefix + "Veh"
        same.append(
            {
                "assay": assay,
                "n_tug": len(ffar),
                "n_sstr": len(sstr),
                "same_in_order": (ffar[q].values == sstr[q].values).sum(),
                "same_unordered": len(set(ffar[q].values) & set(sstr[q].values)),
            }
        )
    k = source(folder, "SSTR2_KD_resorption.txt").set_index("Donor")
    h = source(folder, "SSTR2_KD_RNA.txt").set_index("Donor")
    assert set(k.index) == set(h.index) and k.index.is_unique and h.index.is_unique
    h = h.loc[k.index]
    x = 1 - k.Negative_SST / k.Negative_wo
    y = 1 - k.siSSTR2_SST / k.siSSTR2_wo
    check.extend(
        [
            paired(
                k.Negative_wo,
                k.Negative_SST,
                "vehicle vs somatostatin in control",
                "receptor_study",
            ),
            paired(
                k.siSSTR2_wo,
                k.siSSTR2_SST,
                "vehicle vs somatostatin with lower SSTR2",
                "receptor_study",
            ),
            paired(
                x, y, "fractional reduction in control vs lower SSTR2", "attenuation"
            ),
            paired(h.Negative, h.siSSTR2, "relative SSTR2 RNA", "expression"),
        ]
    )
    check[-2]["rho_RNA_loss_vs_attenuation"] = spearmanr(
        h.Negative - h.siSSTR2, x - y
    ).statistic
    return pd.DataFrame(primary + check), pd.DataFrame(same)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    df, overlap = treated(args.folder)
    record("interventions", df, args.write)
    record("overlap", overlap, args.write)
    print(
        df[
            [
                "assay",
                "comparison",
                "pairs",
                "lower_second",
                "mean_reduction",
                "lo",
                "hi",
                "mean_fraction",
                "p",
                "holm",
                "paired_t_p",
            ]
        ]
        .round(4)
        .to_string(index=False)
    )
    print(overlap.to_string(index=False))
