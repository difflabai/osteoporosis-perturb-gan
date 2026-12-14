"""Is a drug-target signature useful for predicting independent erosion measurements?"""

import argparse
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "human_targets/cells"))
from erosion import assess, context, curves, get_activity, linear_map, scores

PAIR = ("FDPS", "VDR")
BASELINES = ["mean", *PAIR, "markers", "TRAP", "raw", "pair_direct", "pair_empirical"]
PRIMARY = "pair_separate_3000"


def run(bone, folder, write):
    z, folds = scores(bone, folder, PAIR, "pair", PAIR)
    for gene in PAIR:
        weights = (
            folds[(folds.model == "separate_3000") & (folds.gene == gene)]
            .set_index("fold")
            .estimated
        )
        assert len(weights) == 3 and not weights.eq(0).any()
        scaled = {k: {gene: r[gene] * weights[k]} for k, r in z.items()}
        np.testing.assert_allclose(
            linear_map(scaled, gene), linear_map(z, gene), rtol=1e-8, atol=1e-10
        )
    check = context(bone, folds)
    y = get_activity(folder, z)
    score, decision = assess(z, y, PRIMARY, BASELINES)
    learning = curves(z, y)
    for name, df in {
        "directions": folds,
        "external": check,
        "functional": score,
        "decision": decision,
        "learning": learning,
    }.items():
        text = df.to_csv(index=False, float_format="%.12g")
        p = HERE / (name + ".csv")
        if write:
            p.write_text(text)
        elif p.read_text() != text:
            raise ValueError("Different results: " + name)
    print(folds[folds.model == "separate_3000"].round(4).to_string(index=False))
    print(check[check.model == "separate_3000"].round(4).to_string(index=False))
    print(score.set_index("method").loc[[PRIMARY, *BASELINES]].round(4).to_string())
    print(decision.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bone", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.bone, args.folder, args.write)
