"""Check GPR35 detection and mechanistic context in three public human bone-cell datasets."""

import argparse
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bone_exposure"))
from receptors import tables

# GENCODE v31 GRCh37 lift, gene_name attribute. Drop version and mapping suffixes.
GENES = {
    "GPR35": "ENSG00000178623",
    "GNA13": "ENSG00000120063",
    "GNA12": "ENSG00000146535",
    "GNAI2": "ENSG00000114353",
    "SRC": "ENSG00000197122",
    "FYN": "ENSG00000010810",
    "PDE5A": "ENSG00000138735",
    "MMP9": "ENSG00000100985",
    "ACP5": "ENSG00000102575",
    "ITGB3": "ENSG00000259207",
    "ITGAV": "ENSG00000138448",
    "PTK2B": "ENSG00000120899",
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("external", type=Path)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for name, frame in tables(args.data, args.external, genes=GENES).items():
        dest = HERE / ("marker_" + name + ".csv")
        if args.write:
            frame.to_csv(dest, index=False, float_format="%.9g")
        else:
            pd.testing.assert_frame_equal(
                frame, pd.read_csv(dest), check_dtype=False, atol=1e-7, rtol=1e-6
            )
        print(frame.loc[frame.gene == "GPR35"].to_string(index=False))
