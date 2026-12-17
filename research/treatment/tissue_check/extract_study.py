"""Recover treatment contrasts from the verified human bone counts."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "biopsy"))
from datasets_geo import CENT, ENRICH, EST, labels, series, verify

PANEL = ["CTSK", "CALCR", "SIGLEC15", "ACP5", "DCSTAMP", "OCSTAMP", "TNFRSF11A", "MMP9"]
FORMATION = ["COL1A1", "SPARC", "SP7", "SPP1", "BGLAP", "IBSP", "ALPL", "GJA1"]


def datasets(folder):
    verify(folder)
    for k, key, drug in [
        (CENT, "centrifuged", "denosumab"),
        (ENRICH, "enriched", "denosumab"),
        (EST, "estradiol", "estradiol"),
    ]:
        t, group = series(folder, k)
        old = group < 2
        y = group[old]
        x = t.loc[old].copy()
        # Change the library size *before* combining duplicate symbols.
        (path,) = folder.glob(k + "*.csv.gz")
        raw = pd.read_csv(path, keep_default_na=False, low_memory=False)
        names = labels(folder, k)
        np.testing.assert_array_equal(names.to_numpy(), group)
        counts = raw.loc[:, names.index].to_numpy(dtype=float).T
        s = raw["GeneID" if k == EST else "GeneName"]

        def scaled(target, counts=counts, s=s):
            z = np.log1p(counts * target / counts.sum(axis=1)[:, None])
            return pd.DataFrame(z, columns=s).T.groupby(level=0).mean().T

        pd.testing.assert_frame_equal(scaled(10000), t, check_exact=True)
        for scale, data in [("original", x), ("million", scaled(1000000).loc[old])]:
            info = {
                "reference": "placebo" if k != EST else "older untreated",
                "sample": key,
            }
            for label, panel in [("breakdown", PANEL), ("formation", FORMATION)]:
                if k == EST:
                    continue
                if set(panel) - set(data.columns):
                    raise ValueError("Missing panel markers")
                p = data[panel].mean(axis=1).to_numpy()
                a, b = p[y == 1], p[y == 0]
                info[label + "_difference"] = a.mean() - b.mean()
                info[label + "_pairs_lower"] = int((a[:, None] < b).sum())
                info[label + "_pairs"] = len(a) * len(b)
                info[label + "_leave_max"] = max(
                    max((a.sum() - a) / (len(a) - 1)) - b.mean(),
                    a.mean() - min((b.sum() - b) / (len(b) - 1)),
                )
            yield key, k, drug, "independent", scale, data, y, info
