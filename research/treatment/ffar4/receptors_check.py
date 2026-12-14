"""Check ligand interpretation against three studies of primary human bone cells."""

import argparse
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bone_exposure"))
from receptors import tables

# HGNC symbol queries, 2026-12-12, https://rest.genenames.org/fetch/symbol/{symbol}
GENES = {
    "FFAR4": "ENSG00000186188",
    "FFAR1": "ENSG00000126266",
    "FFAR2": "ENSG00000126262",
    "SSTR2": "ENSG00000180616",
    "C5AR1": "ENSG00000197405",
    "GIPR": "ENSG00000010310",
    "EPHX2": "ENSG00000120915",
    "CTSK": "ENSG00000143387",
    "ACP5": "ENSG00000102575",
}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("bone", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for name, tab in tables(args.bone, args.folder, genes=GENES).items():
        path = HERE / (name + ".csv")
        if args.write:
            tab.to_csv(path, index=False, float_format="%.10g")
        else:
            pd.testing.assert_frame_equal(
                tab, pd.read_csv(path), atol=1e-8, rtol=1e-7, check_dtype=False
            )
        print(name, len(tab))
