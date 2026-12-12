"""Assemble the prespecified NHANES domains. Do not export participant IDs or row-level data."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bone_exposure"))
from survey import COMEDS, FILES, read

CYCLES = "DEF"
WEIGHTS = {"D": "WTSB2YR", "E": "WTSB2YR", "F": "WTSA2YR"}


def publish(tables, write):
    for name, frame in tables.items():
        path = HERE / (name + ".csv")
        if write:
            frame.to_csv(path, index=False, float_format="%.10g")
        else:
            pd.testing.assert_frame_equal(
                frame.reset_index(drop=True),
                pd.read_csv(path, keep_default_na=False, na_values=[""]),
                check_dtype=False,
                rtol=1e-6,
                atol=1e-8,
            )


def modules(folder, rebuild=False):
    path = HERE / "modules.json"
    if rebuild:
        added = {}
        for c, year in zip(CYCLES, [2005, 2007, 2009], strict=True):
            for cat in ["RHQ", "PHYTO", "SPX"] if c != "D" else ["RHQ", "PHYTO"]:
                name = f"{cat}_{c}"
                raw = (folder / (name + ".xpt")).read_bytes()
                assert raw.startswith(b"HEADER RECORD")
                added[name] = {
                    "sha256": hashlib.sha256(raw).hexdigest(),
                    "bytes": len(raw),
                    "url": f"https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{name}.xpt",
                }
        path.write_text(json.dumps(added, indent=2) + "\n")
    FILES.update(json.loads(path.read_text()))


def medicines(t):
    yes = t.RXDUSE.isin([1, 2])
    known = t.RXDUSE.eq(2) | t.RXDDRUG.notna()
    flag = (
        t.RXDDRUG.str.strip()
        .str.upper()
        .str.contains(COMEDS["bone"], regex=True, na=False)
    )
    return flag.astype(float).where(yes & known).groupby(level=0).max()


def people(folder, cycle):
    d = read(folder, "PHYTO", cycle)
    weight = WEIGHTS[cycle]
    # The XPT reader in pandas 1.5 can render SAS numeric zero as 2**-260.
    # These public module fields have no true positive values this small.
    d = d.replace(5.397605346934028e-79, 0.0)
    assert d.index.is_unique and d[weight].ge(0).all()
    expected = {"D": (2506, 22), "E": (2423, 1), "F": (2792, 0)}
    assert (d.URDGNSLC.eq(0).sum(), d.URDGNSLC.eq(1).sum()) == expected[cycle]
    d = d.rename(columns={weight: "sampling"})
    cols = {
        "DEMO": "SDMVSTRA SDMVPSU RIDAGEYR RIAGENDR RIDRETH1 DMDEDUC2 INDFMPIR",
        "BMX": "BMXBMI BMXHT",
        "SMQ": "SMQ020 SMQ040",
        "DIQ": "DIQ010",
        "BIOPRO": "LBXSCR",
        "DXXFEM": "DXAFMRST DXXNKBMD DXXOFBMD",
        "RHQ": "RHQ031 RHD042 RHQ540",
    }
    if cycle != "D":
        cols["SPX"] = "SPXNQFVC SPXNQFV1 SPXNFVC SPXNFEV1"
    for k, v in cols.items():
        z = read(folder, k, cycle)
        assert z.index.is_unique
        d = d.join(z[v.split()], how="left", validate="one_to_one")
    d = d.replace(5.397605346934028e-79, 0.0)
    d["bone_rx"] = medicines(read(folder, "RXQ_RX", cycle))
    assert not d[["SDMVSTRA", "SDMVPSU"]].isna().any().any()
    d["wave"] = cycle
    d["stratum"] = cycle + d.SDMVSTRA.astype(int).astype(str)
    d["psu"] = d.stratum + "-" + d.SDMVPSU.astype(int).astype(str)
    d["smoke"] = np.select(
        [
            d.SMQ020.eq(2),
            d.SMQ020.eq(1) & d.SMQ040.eq(3),
            d.SMQ020.eq(1) & d.SMQ040.isin([1, 2]),
        ],
        ["never", "former", "current"],
        "missing",
    )
    d["education"] = d.DMDEDUC2.where(d.DMDEDUC2.between(1, 5))
    d["diabetes"] = d.DIQ010.map({1: 1.0, 2: 0.0, 3: 0.0})
    d["hormone"] = d.RHQ540.map({1: 1.0, 2: 0.0})
    d["neck"] = d.DXXNKBMD.where(d.DXAFMRST.eq(1))
    d["total"] = d.DXXOFBMD.where(d.DXAFMRST.eq(1))
    d["urine"] = np.log2(d.URXUCR.where(d.URXUCR.gt(0)))
    d["genistein"] = np.log2(d.URXGNS.where(d.URXGNS.gt(0)))
    d["daidzein"] = np.log2(d.URXDAZ.where(d.URXDAZ.gt(0)))
    if cycle != "D":
        good = d.SPXNQFVC.isin(["A", "B"]) & d.SPXNQFV1.isin(["A", "B"])
        d["fev"] = d.SPXNFEV1.where(good & d.SPXNFVC.gt(0) & d.SPXNFEV1.gt(0))
        d["ratio"] = 100 * d.fev / d.SPXNFVC
    return d


def load(folder):
    modules(folder)
    data = pd.concat([people(folder, c) for c in CYCLES], verify_integrity=True)
    design = data.loc[data.sampling > 0, ["wave", "stratum", "psu"]].drop_duplicates()
    assert design.psu.is_unique and design.groupby("stratum").size().min() >= 2
    samples = {}
    flow = []
    stats = []
    for name, cycles in [("bone", CYCLES), ("lung", "EF")]:
        for cycle in cycles:
            d = data.loc[data.wave == cycle]
            restrictions = [
                ("phyto", d.sampling.notna()),
                ("weighted", d.sampling.gt(0)),
                ("urine", d[["urine", "genistein", "daidzein"]].notna().all(axis=1)),
            ]
            if name == "bone":
                restrictions.extend(
                    [
                        ("women55", d.RIAGENDR.eq(2) & d.RIDAGEYR.ge(55)),
                        ("history", d.RHQ031.eq(2) & d.RHD042.eq(7)),
                        ("dxa", d.neck.notna() & d.total.notna()),
                    ]
                )
            else:
                restrictions.extend(
                    [
                        ("aged40to79", d.RIDAGEYR.between(40, 79)),
                        ("ever_smoked", d.smoke.isin(["current", "former"])),
                        ("spirometry", d.fev.notna() & d.ratio.notna()),
                    ]
                )
            for k, keep in restrictions:
                d = d.loc[keep.loc[d.index]]
                flow.append(
                    {"project": name, "wave": cycle, "step": k, "people": len(d)}
                )
            assert len(d) > 0 and (d.URDGNSLC.isin([0, 1])).all()
            d = d.copy()
            d["w"] = d.sampling / len(cycles)
            samples.setdefault(name, []).append(d)
            data_fields = [
                "RIDAGEYR",
                "BMXBMI",
                "LBXSCR",
                "URXGNS",
                "URXDAZ",
                "URXUCR",
                *(["neck", "total"] if name == "bone" else ["fev", "ratio"]),
            ]
            for k in data_fields:
                g = d.loc[d[k].notna()]
                stats.append(
                    {
                        "project": name,
                        "wave": cycle,
                        "variable": k,
                        "people": len(d),
                        "observed": len(g),
                        "survey_mean": np.average(g[k], weights=g.w),
                        "median": g[k].median(),
                        "q10": g[k].quantile(0.1),
                        "q90": g[k].quantile(0.9),
                        "below_limit": g.URDGNSLC.sum()
                        if k == "URXGNS"
                        else g.URDDAZLC.sum()
                        if k == "URXDAZ"
                        else np.nan,
                    }
                )
    pop = {k: pd.concat(v, verify_integrity=True) for k, v in samples.items()}
    shared = len(pop["bone"].index.intersection(pop["lung"].index))
    return (
        pop,
        design,
        {
            "attrition": pd.DataFrame(flow),
            "description": pd.DataFrame(stats),
            "samples": pd.DataFrame(
                [{"bone": len(pop["bone"]), "lung": len(pop["lung"]), "shared": shared}]
            ),
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    if a.write:
        modules(a.folder, True)
    pop, design, metadata = load(a.folder)
    print(metadata["samples"].to_string(index=False))
    print(
        metadata["description"]
        .query("variable=='URXGNS'")
        .round(3)
        .to_string(index=False)
    )
    publish(metadata, a.write)
