"""Train the same released proposal model on development gene responses."""

import argparse
import sys

from common import ROOT, SEEDS, save
from shortlist import examples_for, fit_features

sys.path.insert(0, str(ROOT / "image_counts"))
from generator_study import inspect


def main(seed, check, original):
    raw, x = fit_features(100)
    examples = examples_for(raw, x, seed)
    if seed == 22 and not original:
        examples = examples[::-1].copy()
    bank, log = inspect(seed, examples)
    if seed == 22 and original:
        raise RuntimeError(
            "Original fit completed on this system. No archived results overwritten."
        )
    save(f"draws_{seed}.csv", bank, check)
    save(f"spread_{seed}.csv", log, check)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("seed", type=int, choices=SEEDS)
    p.add_argument("--check", action="store_true")
    p.add_argument("--original", action="store_true")
    args = p.parse_args()
    main(args.seed, args.check, args.original)
